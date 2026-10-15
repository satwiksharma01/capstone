"""Add an opt-in, read-only diagnostic export to pinned resolution XFOIL."""

import hashlib
from pathlib import Path

from tools.patch_resolution import replace_once


SCHEMA_VERSION = 1
RESOLUTION_XOPER_SHA256 = "c1b8c017dced94f14cc0b57b66eea8591bb025a34f5c976125e501029cab1361"

WRITER = """
C---- Raw diagnostic primitives; no solver or BL state is modified.
      SUBROUTINE DXDUMP(FNAME1,LDXREADY)
      INCLUDE 'XFOIL.INC'
      CHARACTER*(*) FNAME1
      LOGICAL LDXREADY, LDXCONV, LDXFLOW, LMAPPED
      INTEGER LU, IOS, NWAVL
C
      IF(LEN_TRIM(FNAME1).EQ.0) THEN
        WRITE(*,*) 'DXPR: filename required.'
        STOP 1
      ENDIF
      IF(N.LT.1 .OR. N.GT.IQX) THEN
        WRITE(*,*) 'DXPR: invalid surface count.'
        STOP 1
      ENDIF
      NWAVL = 0
      IF(LWAKE) THEN
        IF(NW.LT.0 .OR. NW.GT.IWX) THEN
          WRITE(*,*) 'DXPR: invalid wake count.'
          STOP 1
        ENDIF
        NWAVL = NW
      ENDIF
      IF(N+NWAVL.GT.IZX) THEN
        WRITE(*,*) 'DXPR: invalid surface-plus-wake count.'
        STOP 1
      ENDIF
      CHSQ = (XTE-XLE)**2 + (YTE-YLE)**2
      IF(CHORD.LE.0.0 .OR. CHSQ.LE.0.0) THEN
        WRITE(*,*) 'DXPR: invalid chord.'
        STOP 1
      ENDIF
C
      LDXCONV = .FALSE.
      LDXFLOW = .FALSE.
      IF(LDXREADY) THEN
        IF(LVISC .AND. LVCONV) THEN
          IF(RMSBL.LT.1.0E-4) LDXCONV = .TRUE.
        ENDIF
      ENDIF
      IF(LDXCONV) THEN
        IF(LIPAN .AND. LBLINI) THEN
          IF(MINF.EQ.0.0 .AND. QINF.GT.0.0) THEN
            LDXFLOW = .TRUE.
          ENDIF
        ENDIF
      ENDIF
      IF(LDXFLOW) THEN
        DO IS=1,2
          IF(NBL(IS).LT.2 .OR. NBL(IS).GT.IVX) THEN
            LDXFLOW = .FALSE.
          ENDIF
          IF(IBLTE(IS).LT.2 .OR. IBLTE(IS).GT.NBL(IS)) THEN
            LDXFLOW = .FALSE.
          ENDIF
        ENDDO
      ENDIF
C
      OPEN(NEWUNIT=LU,FILE=TRIM(FNAME1),
     &     STATUS='REPLACE',IOSTAT=IOS)
      IF(IOS.NE.0) GO TO 900
      WRITE(LU,'(A)',IOSTAT=IOS) 'XFOIL_DIAGNOSTICS 1'
      IF(IOS.NE.0) GO TO 900
      WRITE(LU,1000,IOSTAT=IOS) 'COUNTS',N,NWAVL,NWNODE
      IF(IOS.NE.0) GO TO 900
      WRITE(LU,1010,IOSTAT=IOS) 'FLAGS',LDXREADY,LVISC,LWAKE,
     &     LIPAN,LBLINI,LVCONV,LDXCONV,LDXFLOW
      IF(IOS.NE.0) GO TO 900
      WRITE(LU,1020,IOSTAT=IOS) 'GEOMETRY',XLE,YLE,XTE,YTE,
     &     CHORD,WAKLEN,WAKLEN*CHORD
      IF(IOS.NE.0) GO TO 900
C---- Both surfaces use XFOIL's single shared amplification criterion.
      WRITE(LU,1030,IOSTAT=IOS) 'REQUESTED',REINF1,MINF1,
     &     ACRIT,ACRIT,XSTRIP(1),XSTRIP(2)
      IF(IOS.NE.0) GO TO 900
      DO I=1,N
        XOC = ((X(I)-XLE)*(XTE-XLE)+(Y(I)-YLE)*(YTE-YLE))/CHSQ
        YOC = ((Y(I)-YLE)*(XTE-XLE)-(X(I)-XLE)*(YTE-YLE))/CHSQ
        WRITE(LU,1040,IOSTAT=IOS) 'PANEL',I,S(I),X(I),Y(I),
     &       XOC,YOC
        IF(IOS.NE.0) GO TO 900
      ENDDO
      IF(LWAKE) THEN
        DO IW=1,NWAVL
          I = N+IW
          XOC = ((X(I)-XLE)*(XTE-XLE)+(Y(I)-YLE)*(YTE-YLE))/CHSQ
          YOC = ((Y(I)-YLE)*(XTE-XLE)-(X(I)-XLE)*(YTE-YLE))/CHSQ
          WRITE(LU,1040,IOSTAT=IOS) 'WAKE',IW,S(I),X(I),Y(I),
     &         XOC,YOC
          IF(IOS.NE.0) GO TO 900
        ENDDO
      ENDIF
      IF(LDXREADY) THEN
        WRITE(LU,1050,IOSTAT=IOS) 'SOLVED',ALFA/DTOR,REINF,MINF,
     &       QINF,GAMM1
        IF(IOS.NE.0) GO TO 900
        WRITE(LU,1060,IOSTAT=IOS) 'RESIDUAL',RMSBL,RMXBL,RLX
        IF(IOS.NE.0) GO TO 900
      ENDIF
      IF(LDXCONV) THEN
        WRITE(LU,1030,IOSTAT=IOS) 'COEFFICIENTS',CL,CD,CDP,CM,
     &       XOCTR(1),XOCTR(2)
        IF(IOS.NE.0) GO TO 900
      ENDIF
      IF(LDXFLOW) THEN
        WRITE(LU,1100,IOSTAT=IOS) 'BL_COUNTS',NBL(1),NBL(2),
     &       IBLTE(1),IBLTE(2),ITRAN(1),ITRAN(2)
        IF(IOS.NE.0) GO TO 900
        DO I=1,N
          IS = 1
          IF(GAM(I).LT.0.0) IS = 2
          IF(IS.EQ.1) THEN
            IBL = IBLTE(IS)-I+1
          ELSE
            IBL = IBLTE(IS)+I-N
          ENDIF
C---- IPAN(1,IS) is uninitialized; logical AND cannot guard its read.
          LMAPPED = .FALSE.
          IF(IBL.GE.2) THEN
            IF(IBL.LE.IBLTE(IS) .AND. IBL.LE.NBL(IS)) THEN
              IF(IBL.LE.IVX) THEN
                IF(IPAN(IBL,IS).EQ.I) THEN
                  LMAPPED = .TRUE.
                ENDIF
              ENDIF
            ENDIF
          ENDIF
          IF(LMAPPED) THEN
            WRITE(LU,1070,IOSTAT=IOS) 'SFLOW',I,IS,IBL,GAM(I),
     &           DSTR(IBL,IS),THET(IBL,IS),TAU(IBL,IS),CPV(I)
          ELSE
            WRITE(LU,1000,IOSTAT=IOS) 'SFLOW_MISSING',I,IS,IBL
          ENDIF
          IF(IOS.NE.0) GO TO 900
        ENDDO
        IF(LWAKE) THEN
          DO IW=1,NWAVL
            IBL = IBLTE(2)+IW
            LMAPPED = .FALSE.
            IF(IBL.GE.2) THEN
              IF(IBL.LE.NBL(2) .AND. IBL.LE.IVX) THEN
                IF(IPAN(IBL,2).EQ.N+IW) LMAPPED = .TRUE.
              ENDIF
            ENDIF
            IF(LMAPPED) THEN
              WRITE(LU,1080,IOSTAT=IOS) 'WFLOW',IW,IBL,
     &             UEDG(IBL,2),DSTR(IBL,2),THET(IBL,2)
            ELSE
              WRITE(LU,1090,IOSTAT=IOS) 'WFLOW_MISSING',IW,IBL
            ENDIF
            IF(IOS.NE.0) GO TO 900
          ENDDO
        ENDIF
      ENDIF
      WRITE(LU,'(A)',IOSTAT=IOS) 'END'
      IF(IOS.NE.0) GO TO 900
      CLOSE(LU,IOSTAT=IOS)
      IF(IOS.NE.0) GO TO 900
      RETURN
C
  900 WRITE(*,*) 'DXPR: diagnostic file I/O failed, IOSTAT=',IOS
      STOP 1
 1000 FORMAT(A,3(1X,I8))
 1010 FORMAT(A,8(1X,L1))
 1020 FORMAT(A,7(1X,ES24.16E3))
 1030 FORMAT(A,6(1X,ES24.16E3))
 1040 FORMAT(A,1X,I8,5(1X,ES24.16E3))
 1050 FORMAT(A,5(1X,ES24.16E3))
 1060 FORMAT(A,3(1X,ES24.16E3))
 1070 FORMAT(A,3(1X,I8),5(1X,ES24.16E3))
 1080 FORMAT(A,2(1X,I8),3(1X,ES24.16E3))
 1090 FORMAT(A,2(1X,I8))
 1100 FORMAT(A,6(1X,I8))
      END
"""


def patched_source(text):
    text = replace_once(text, "      LOGICAL LRECALC, LCPX",
                        "      LOGICAL LRECALC, LCPX, LDXREADY", "OPER logical")
    text = replace_once(text, "      LCPX = .FALSE.",
                        "      LCPX = .FALSE.\n      LDXREADY = .FALSE.", "OPER entry")
    anchor = "      ELSE\n        LRECALC = .FALSE.\n      ENDIF\nC\n"
    text = replace_once(text, anchor + "      IF(COMAND.EQ.'    ') THEN",
                        anchor + "      IF(COMAND.NE.'DXPR') LDXREADY = .FALSE.\nC\n"
                        "      IF(COMAND.EQ.'    ') THEN", "command invalidation")
    start = "      ELSEIF(COMAND.EQ.'ALFA' .OR.\n"
    end = "      ELSEIF(COMAND.EQ.'CLI ') THEN"
    if text.count(start) != 1 or text.count(end) != 1:
        raise ValueError("ALFA: expected exactly one command branch")
    prefix, tail = text.split(start)
    alfa, suffix = tail.split(end)
    anchor = "       IF(LVISC) CALL VISCAL(ITMAX)\n       CALL CPX\n       CALL FCPMIN"
    alfa = replace_once(alfa, anchor,
                        anchor + "\n       IF(LVISC) LDXREADY = .TRUE.", "ALFA completion")
    text = prefix + start + alfa + end + suffix
    anchor = "      ELSEIF(COMAND.EQ.'DUMP') THEN\n       CALL BLDUMP(COMARG)"
    text = replace_once(text, anchor,
                        "      ELSEIF(COMAND.EQ.'DXPR') THEN\n"
                        "       CALL DXDUMP(COMARG,LDXREADY)\nC\n" + anchor,
                        "DXPR command")
    anchor = "     & /'   DUMP f   Output Ue,Dstar,Theta,Cf vs s,x,y to file'"
    text = replace_once(text, anchor,
                        "     & /'   DXPR f   Export raw diagnostic state to file'\n" + anchor,
                        "DXPR help")
    result = text.rstrip() + "\n" + WRITER
    for number, line in enumerate(result.splitlines(), 1):
        if len(line) > 72 and line[:1] not in "Cc*!" and line[72:].strip() and "!" not in line[:72]:
            raise ValueError(f"xoper.f:{number}: active source exceeds fixed column 72")
    return result


def patch_sources(source_root):
    """Validate the exact resolution-patched source before any source write."""
    path = Path(source_root) / "src/xoper.f"
    before = path.read_bytes()
    pin = hashlib.sha256(before).hexdigest()
    if pin != RESOLUTION_XOPER_SHA256:
        raise ValueError("Diagnostic xoper.f SHA256 does not match the pinned resolution source.")
    after = patched_source(before.decode("latin1").replace("\r\n", "\n")).encode("latin1")
    manifest = {"schema_version": SCHEMA_VERSION, "patch_revision": 1,
                "command": "DXPR filename", "files": {"src/xoper.f": {
                    "before_sha256": pin,
                    "after_sha256": hashlib.sha256(after).hexdigest()}}}
    path.write_bytes(after)
    return manifest
