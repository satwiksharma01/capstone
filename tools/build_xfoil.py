"""Build pinned XFOIL sources with an explicit compiler and preserved build evidence."""

import argparse
import hashlib
import json
import ntpath
import os
import re
import stat
import subprocess
from pathlib import Path, PurePosixPath
from zipfile import ZipFile


SOURCE_ARCHIVE_SHA256 = "940bdb5be4d0345a5062cfb430c90d1d9411f4db00ca283a48e5a1de940d08c7"
FORTRAN_SOURCES = ["src/" + name + ".f" for name in (
    "xfoil xpanel xoper xtcam xgdes xqdes xmdes xsolve xbl xblsys xpol xplots "
    "pntops xgeom xutils modify blplot polplt aread naca spline plutil iopol gui "
    "sort dplot profil userio frplot0").split()] + ["plotlib/" + name + ".f" for name in (
    "plt_base plt_font plt_util plt_color set_subs gw_subs ps_subs").split()]


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def extract_source(archive, destination):
    """Validate every ZIP path before writing any member."""
    destination = Path(destination).resolve()
    with ZipFile(archive) as source:
        for member in source.infolist():
            parts = PurePosixPath(member.filename).parts
            if (not parts or parts[0] != "Xfoil699src" or ".." in parts
                    or "\\" in member.orig_filename or "\x00" in member.orig_filename
                    or ntpath.splitdrive(member.filename)[0]
                    or stat.S_ISLNK(member.external_attr >> 16)):
                raise ValueError(f"Unsafe source archive member: {member.filename}")
            target = destination.joinpath(*parts).resolve()
            if not target.is_relative_to(destination):
                raise ValueError(f"Source archive path escapes destination: {member.filename}")
        for member in source.infolist():
            target = destination.joinpath(*PurePosixPath(member.filename).parts)
            if member.is_dir():
                target.mkdir(parents=True, exist_ok=True)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(source.read(member))
    return destination / "Xfoil699src"


def source_hashes(root):
    return {path.relative_to(root).as_posix(): sha256(path) for path in sorted(root.rglob("*"))
            if path.is_file() and path.suffix.lower() in (".f", ".inc")}


def headless_backend(root):
    symbols = set()
    for name in FORTRAN_SOURCES:
        for line in (root / name).read_text(encoding="ascii").splitlines():
            if line and line[0] not in "Cc*!":
                symbols.update(symbol.lower() for symbol in re.findall(r"\bCALL\s+(GWX\w+)\b", line, re.I))
    if "gwxrevflag" not in symbols:
        raise ValueError("Expected plot-library initialization call GWXREVFLAG is missing.")
    lines = ["#include <stdio.h>", "#include <stdlib.h>",
             "void gwxrevflag_(int *p) { *p = 0; }"]
    for symbol in sorted(symbols - {"gwxrevflag"}):
        lines.append(f'void {symbol}_(void) {{ fputs("Headless XFOIL: {symbol} called\\n", stderr); abort(); }}')
    return "\n".join(lines) + "\n", sorted(symbols)


def build_solver(toolchain, source_archive, output, precision="double", resolution_controls=False, bounds_check=False,
                 diagnostics=False, headless_plot_fix=False):
    if diagnostics and (precision != "double" or not bounds_check or not resolution_controls):
        raise ValueError("diagnostics require double precision, bounds checking, and resolution controls.")
    output = Path(output).resolve()
    if output.exists():
        raise FileExistsError(f"Build output must be a fresh directory: {output}")
    source_archive = Path(source_archive).resolve(strict=True)
    if sha256(source_archive) != SOURCE_ARCHIVE_SHA256:
        raise ValueError("XFOIL source archive SHA256 does not match the pinned official source.")
    if precision not in ("single", "double"):
        raise ValueError("Precision must be single or double.")
    toolchain = Path(toolchain).resolve(strict=True)
    fc, cc = [toolchain / "bin" / name for name in ("gfortran.exe", "gcc.exe")]
    for compiler in (fc, cc):
        if not compiler.is_file():
            raise ValueError(f"Compiler executable missing: {compiler}")
    output.mkdir(parents=True, exist_ok=False)
    env = os.environ.copy()
    search_overrides = ("GCC_EXEC_PREFIX", "COMPILER_PATH", "LIBRARY_PATH", "CPATH", "C_INCLUDE_PATH",
                        "CPLUS_INCLUDE_PATH", "OBJC_INCLUDE_PATH", "GFORTRAN_INCLUDE_PATH")
    for name in search_overrides:
        env.pop(name, None)
    env["LC_ALL"] = "C"
    env["SOURCE_DATE_EPOCH"] = "0"
    env["PATH"] = str(toolchain / "bin") + os.pathsep + env.get("PATH", "")
    manifest = {"protocol_version": 1, "state": "preparing", "source_archive": str(source_archive),
                "source_archive_sha256": SOURCE_ARCHIVE_SHA256, "precision": precision,
                "resolution_controls": bool(resolution_controls), "bounds_check": bool(bounds_check), "toolchain": str(toolchain),
                "child_environment": {"PATH_prepend": str(toolchain / "bin"), "LC_ALL": "C", "SOURCE_DATE_EPOCH": "0",
                                      "cleared_compiler_search_overrides": list(search_overrides)},
                "training_gate": "blocked", "backend": "Preserved Fortran plotting; GWX headless boundary aborts on graphical operations"}
    manifest_path = output / "manifest.json"

    def save():
        manifest_path.write_text(json.dumps(manifest, indent=2, allow_nan=False) + "\n", encoding="utf-8")

    save()
    try:
        root = extract_source(source_archive, output / "source")
        manifest["source_original_sha256"] = source_hashes(root)
        if resolution_controls:
            from tools.patch_resolution import patch_sources
            manifest["resolution_patch"] = patch_sources(root)
            manifest["patch_driver_sha256"] = sha256(Path(__file__).with_name("patch_resolution.py"))
        else:
            manifest["resolution_patch"] = None
        if diagnostics:
            from tools.patch_diagnostics import SCHEMA_VERSION, patch_sources
            manifest["diagnostics"] = True
            manifest["diagnostic_schema_version"] = SCHEMA_VERSION
            manifest["diagnostic_patch"] = patch_sources(root)
            manifest["diagnostic_patch_driver_sha256"] = sha256(Path(__file__).with_name("patch_diagnostics.py"))
        if headless_plot_fix:
            from tools.patch_plotting import patch_sources
            manifest["headless_plot_fix"] = True
            manifest["plotting_patch"] = patch_sources(root)
            manifest["plotting_patch_driver_sha256"] = sha256(Path(__file__).with_name("patch_plotting.py"))
        manifest["source_patched_sha256"] = source_hashes(root)
        manifest["build_driver_sha256"] = sha256(__file__)
        manifest["capacity_declarations"] = [line.strip() for line in (root / "src/XFOIL.INC").read_text().splitlines()
                                              if line.startswith("      PARAMETER")]
        backend, symbols = headless_backend(root)
        (output / "headless_gwx.c").write_text(backend, encoding="ascii", newline="\n")
        manifest["headless_backend_sha256"] = sha256(output / "headless_gwx.c")
        manifest["headless_gwx_symbols"] = symbols
        (output / "precision_probe.f90").write_text(
            "program precision_probe\n  print *, storage_size(1.0), storage_size(1.0d0)\nend program precision_probe\n",
            encoding="ascii", newline="\n")
        manifest["precision_probe_source_sha256"] = sha256(output / "precision_probe.f90")
        flags = ["-O2", "-std=legacy", "-ffp-contract=off"]
        if precision == "double":
            flags += ["-fdefault-real-8", "-fdefault-double-8"]
        if bounds_check:
            flags += ["-fcheck=bounds"]
        manifest["fortran_flags"] = flags
        manifest["c_flags"] = ["-O2"]
        metadata_commands = [[str(compiler), option] for compiler in (fc, cc)
                             for option in ("--version", "-dumpmachine", "-dumpversion", "-print-search-dirs")]
        manifest["compiler_queries"] = []
        for command in metadata_commands:
            result = subprocess.run(command, cwd=output, env=env, text=True,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=True)
            manifest["compiler_queries"].append({"command": command, "output": result.stdout})
        binary_names = {"gfortran.exe", "gcc.exe", "f951.exe", "cc1.exe", "as.exe", "ld.exe", "collect2.exe", "liblto_plugin.dll"}
        manifest["toolchain_binary_sha256"] = {
            path.relative_to(toolchain).as_posix(): sha256(path) for path in sorted(toolchain.rglob("*"))
            if path.is_file() and (path.name in binary_names or path.suffix.lower() in (".a", ".o"))}
        obj = output / "obj"
        obj.mkdir()
        includes = ["-I", "source/Xfoil699src/src", "-I", "source/Xfoil699src/plotlib"]
        objects = ["obj/" + name.replace("/", "_").replace(".f", ".o") for name in FORTRAN_SOURCES]
        commands = [[str(fc), *flags, *includes, "-c", "source/Xfoil699src/" + source, "-o", target]
                    for source, target in zip(FORTRAN_SOURCES, objects)]
        commands += [[str(cc), "-O2", "-c", "headless_gwx.c", "-o", "obj/headless_gwx.o"],
                     [str(fc), *flags, "-static", "-Wl,--no-insert-timestamp", *objects, "obj/headless_gwx.o", "-o", "xfoil.exe"],
                     [str(fc), *flags, "-static", "-Wl,--no-insert-timestamp", "precision_probe.f90", "-o", "precision_probe.exe"],
                     [str(output / "precision_probe.exe")]]
        manifest["commands"] = commands
        manifest["state"] = "building"
        save()
        with (output / "compiler.log").open("w", encoding="utf-8", newline="\n") as log:
            for command in commands[:-1]:
                log.write(json.dumps(command) + "\n")
                log.flush()
                result = subprocess.run(command, cwd=output, env=env, text=True,
                                        stdout=log, stderr=subprocess.STDOUT)
                log.flush()
                if result.returncode:
                    raise subprocess.CalledProcessError(result.returncode, command)
            probe = subprocess.run(commands[-1], cwd=output, env=env, text=True,
                                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=True)
            log.write(probe.stdout)
        bits = probe.stdout.split()
        expected = ["64", "64"] if precision == "double" else ["32", "64"]
        if bits != expected:
            raise ValueError(f"Precision probe returned {bits}; expected {expected}.")
        manifest["precision_probe"] = {"real_bits": int(bits[0]), "double_precision_bits": int(bits[1]),
                                       "output": probe.stdout, "executable_sha256": sha256(output / "precision_probe.exe")}
        manifest["executable_sha256"] = sha256(output / "xfoil.exe")
        manifest["state"] = "success"
        save()
        return manifest
    except Exception as error:
        manifest["state"] = "failed"
        manifest["error"] = f"{type(error).__name__}: {error}"
        save()
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--toolchain", type=Path, required=True)
    parser.add_argument("--source-archive", type=Path, default=Path("tools/xfoil/Xfoil699src.zip"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--precision", choices=("single", "double"), default="double")
    parser.add_argument("--resolution-controls", action="store_true")
    parser.add_argument("--bounds-check", action="store_true")
    parser.add_argument("--diagnostics", action="store_true")
    parser.add_argument("--headless-plot-fix", action="store_true")
    args = parser.parse_args()
    result = build_solver(args.toolchain, args.source_archive, args.output, args.precision, args.resolution_controls,
                          args.bounds_check, args.diagnostics, args.headless_plot_fix)
    print(json.dumps({key: result[key] for key in ("state", "precision", "resolution_controls", "executable_sha256")}, indent=2))


if __name__ == "__main__":
    main()
