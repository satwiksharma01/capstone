import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


OPER_FIXTURE = """      SUBROUTINE OPER
      INCLUDE 'XFOIL.INC'
      LOGICAL LRECALC, LCPX
      LCPX = .FALSE.
      IF(COMAND(1:1).EQ.'!') THEN
        COMAND = COMOLD
      ELSE
        LRECALC = .FALSE.
      ENDIF
C
      IF(COMAND.EQ.'    ') THEN
       RETURN
      ENDIF
     & /'   DUMP f   Output Ue,Dstar,Theta,Cf vs s,x,y to file'
      ELSEIF(COMAND.EQ.'ALFA' .OR.
     &       COMAND.EQ.'A   '     ) THEN
       IF(LVISC) CALL VISCAL(ITMAX)
       CALL CPX
       CALL FCPMIN
      ELSEIF(COMAND.EQ.'CLI ') THEN
       IF(LVISC) CALL VISCAL(ITMAX)
      ELSEIF(COMAND.EQ.'DUMP') THEN
       CALL BLDUMP(COMARG)
      ENDIF
      END
"""


class DiagnosticPatchTests(unittest.TestCase):
    def source(self, directory, text=OPER_FIXTURE):
        root = Path(directory)
        (root / "src").mkdir()
        (root / "src/xoper.f").write_bytes(text.encode("latin1"))
        return root

    def test_source_pin_is_checked_before_any_write(self):
        from tools.patch_diagnostics import patch_sources
        with tempfile.TemporaryDirectory() as directory:
            root = self.source(directory)
            before = (root / "src/xoper.f").read_bytes()
            with self.assertRaisesRegex(ValueError, "SHA256"):
                patch_sources(root)
            self.assertEqual((root / "src/xoper.f").read_bytes(), before)

    def test_missing_anchor_is_checked_before_any_write(self):
        from tools.patch_diagnostics import patch_sources
        with tempfile.TemporaryDirectory() as directory:
            root = self.source(directory, OPER_FIXTURE.replace("       CALL FCPMIN\n", ""))
            before = (root / "src/xoper.f").read_bytes()
            pin = hashlib.sha256(before).hexdigest()
            with patch("tools.patch_diagnostics.RESOLUTION_XOPER_SHA256", pin):
                with self.assertRaisesRegex(ValueError, "ALFA"):
                    patch_sources(root)
            self.assertEqual((root / "src/xoper.f").read_bytes(), before)

    def test_patch_exports_raw_state_with_current_alfa_guard_and_hashes(self):
        from tools.patch_diagnostics import patch_sources
        with tempfile.TemporaryDirectory() as directory:
            root = self.source(directory)
            path = root / "src/xoper.f"
            before = path.read_bytes()
            pin = hashlib.sha256(before).hexdigest()
            with patch("tools.patch_diagnostics.RESOLUTION_XOPER_SHA256", pin):
                manifest = patch_sources(root)
            after = path.read_bytes()
            text = after.decode("latin1")
            self.assertEqual(manifest["schema_version"], 1)
            self.assertEqual(manifest["files"]["src/xoper.f"], {
                "before_sha256": pin,
                "after_sha256": hashlib.sha256(after).hexdigest(),
            })
            self.assertEqual(text.count("LDXREADY = .TRUE."), 1)
            self.assertIn("      LDXREADY = .FALSE.\n", text)
            reset = text.index("IF(COMAND.NE.'DXPR') LDXREADY = .FALSE.")
            self.assertGreater(reset, text.index("        COMAND = COMOLD"))
            self.assertLess(reset, text.index("      IF(COMAND.EQ.'    ')"))
            self.assertIn("CALL DXDUMP(COMARG,LDXREADY)", text)
            self.assertIn("STATUS='REPLACE',IOSTAT=IOS", text)
            self.assertIn("NEWUNIT=LU", text)
            self.assertIn("ES24.16E3", text)
            writer = text.split("      SUBROUTINE DXDUMP", 1)[1]
            self.assertNotIn("CALL ", writer)
            self.assertNotIn("HSTINV", writer)
            self.assertNotIn("HKIN", writer)
            self.assertIn("IF(LWAKE) THEN\n        IF(NW.LT.0", writer)
            self.assertIn("IF(IBL.GE.2) THEN", writer)
            self.assertIn("IF(IPAN(IBL,IS).EQ.I) THEN", writer)
            self.assertIn("WRITE(LU,1100,IOSTAT=IOS) 'BL_COUNTS'", writer)
            self.assertIn("      IF(LDXFLOW) THEN\n        WRITE(LU,1100,IOSTAT=IOS) 'BL_COUNTS'", writer)
            self.assertIn("ITRAN(1),ITRAN(2)", writer)
            for line in text.splitlines():
                if line[:1] not in "Cc*!":
                    self.assertLessEqual(len(line), 72, line)


if __name__ == "__main__":
    unittest.main()
