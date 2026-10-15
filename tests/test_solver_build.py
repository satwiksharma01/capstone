import hashlib
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile, ZipInfo

from tools.build_xfoil import build_solver, extract_source


class SolverBuildTests(unittest.TestCase):
    def archive(self, root):
        path = root / "source.zip"
        with ZipFile(path, "w") as archive:
            archive.writestr("Xfoil699src/src/XFOIL.INC", "      PARAMETER (IQX=500, IWX=36, IPX=5, ISX=2)\n")
            from tools.build_xfoil import FORTRAN_SOURCES
            for name in FORTRAN_SOURCES:
                archive.writestr("Xfoil699src/" + name,
                                 "      CALL GWXREVFLAG(I)\n      CALL GWXCLEAR\n      END\n")
        return path

    def toolchain(self, root):
        directory = root / "compiler" / "bin"
        directory.mkdir(parents=True)
        for name in ("gfortran.exe", "gcc.exe"):
            (directory / name).write_bytes(name.encode())
        return directory.parent

    def test_refuses_unpinned_source_and_existing_output_before_any_compiler(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            archive = self.archive(root)
            compiler = self.toolchain(root)
            with patch("tools.build_xfoil.subprocess.run") as run:
                with self.assertRaisesRegex(ValueError, "SHA256"):
                    build_solver(compiler, archive, root / "bad")
                self.assertFalse((root / "bad").exists())
                output = root / "existing"
                output.mkdir()
                keep = output / "keep.txt"
                keep.write_text("keep")
                with self.assertRaises(FileExistsError):
                    build_solver(compiler, archive, output)
                self.assertEqual(keep.read_text(), "keep")
                run.assert_not_called()

    def test_extraction_rejects_escape_and_windows_drive_members(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for member in ("../escape.f", "Xfoil699src/../../escape.f", "C:/escape.f", "Xfoil699src/\\escape.f"):
                with self.subTest(member=member):
                    archive = root / "bad.zip"
                    with ZipFile(archive, "w") as stream:
                        info = ZipInfo("placeholder")
                        info.filename = member
                        stream.writestr(info, "danger")
                    with self.assertRaises(ValueError):
                        extract_source(archive, root / "extracted")
                    self.assertFalse((root / "escape.f").exists())

    def test_double_build_freezes_manifest_before_compile_and_preserves_fortran(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            archive = self.archive(root)
            compiler = self.toolchain(root)
            output = root / "build"
            calls = []
            original_path = os.environ.get("PATH")

            def run(command, **kwargs):
                calls.append(command)
                self.assertEqual(kwargs["env"]["LC_ALL"], "C")
                self.assertEqual(kwargs["env"]["SOURCE_DATE_EPOCH"], "0")
                self.assertNotIn("CPATH", kwargs["env"])
                if "-c" in command or "-o" in command:
                    manifest = json.loads((output / "manifest.json").read_text())
                    self.assertEqual(manifest["state"], "building")
                    self.assertTrue(manifest["commands"])
                    target = output / command[command.index("-o") + 1]
                    target.write_bytes(b"fake compiled output")
                if command[0].endswith("precision_probe.exe"):
                    return subprocess.CompletedProcess(command, 0, "64 64\n")
                return subprocess.CompletedProcess(command, 0, "fake compiler\n")

            pin = hashlib.sha256(archive.read_bytes()).hexdigest()
            with patch("tools.build_xfoil.SOURCE_ARCHIVE_SHA256", pin), patch("tools.build_xfoil.subprocess.run", run):
                manifest = build_solver(compiler, archive, output)
            self.assertEqual(manifest["state"], "success")
            self.assertEqual(os.environ.get("PATH"), original_path)
            self.assertEqual(manifest["precision_probe"]["real_bits"], 64)
            self.assertEqual(manifest["precision_probe"]["double_precision_bits"], 64)
            self.assertEqual(manifest["source_original_sha256"], manifest["source_patched_sha256"])
            for command in calls:
                if "-c" in command and command[0].endswith("gfortran.exe"):
                    self.assertIn("-fdefault-real-8", command)
                    self.assertIn("-fdefault-double-8", command)
                    self.assertIn("-ffp-contract=off", command)
            stub = (output / "headless_gwx.c").read_text()
            self.assertIn("void gwxclear_", stub)
            self.assertIn("abort()", stub)
            self.assertIn("*p = 0", stub)
            self.assertIn("-Wl,--no-insert-timestamp", manifest["commands"][-3])

    def test_failed_compile_keeps_sources_log_and_error_manifest(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            archive = self.archive(root)
            compiler = self.toolchain(root)
            output = root / "failed"

            def run(command, **kwargs):
                if "-c" in command:
                    kwargs["stdout"].write("intentional compiler failure\n")
                    return subprocess.CompletedProcess(command, 1)
                return subprocess.CompletedProcess(command, 0, "fake compiler\n")

            pin = hashlib.sha256(archive.read_bytes()).hexdigest()
            with patch("tools.build_xfoil.SOURCE_ARCHIVE_SHA256", pin), patch("tools.build_xfoil.subprocess.run", run):
                with self.assertRaises(subprocess.CalledProcessError):
                    build_solver(compiler, archive, output, precision="single")
            manifest = json.loads((output / "manifest.json").read_text())
            self.assertEqual(manifest["state"], "failed")
            self.assertIn("CalledProcessError", manifest["error"])
            self.assertIn("intentional compiler failure", (output / "compiler.log").read_text())
            self.assertTrue((output / "source/Xfoil699src/src/XFOIL.INC").exists())

    def test_bounds_checked_single_precision_applies_to_every_fortran_compile_and_probe(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            archive = self.archive(root)
            compiler = self.toolchain(root)
            output = root / "checked"

            def run(command, **kwargs):
                if "-o" in command:
                    (output / command[command.index("-o") + 1]).write_bytes(b"fake output")
                text = "32 64\n" if command[0].endswith("precision_probe.exe") else "fake compiler\n"
                return subprocess.CompletedProcess(command, 0, text)

            pin = hashlib.sha256(archive.read_bytes()).hexdigest()
            with patch("tools.build_xfoil.SOURCE_ARCHIVE_SHA256", pin), patch("tools.build_xfoil.subprocess.run", run):
                manifest = build_solver(compiler, archive, output, precision="single", bounds_check=True)
            self.assertTrue(manifest["bounds_check"])
            self.assertEqual(manifest["precision_probe"]["real_bits"], 32)
            for command in manifest["commands"]:
                if command[0].endswith("gfortran.exe"):
                    self.assertIn("-fcheck=bounds", command)
                    self.assertNotIn("-fdefault-real-8", command)
            self.assertIn("-fcheck=bounds", manifest["commands"][-2])


if __name__ == "__main__":
    unittest.main()
