"""Draft array/wake-only patch for the exact archived XFOIL 6.99 source.

Run only after independently testing an unchanged-capacity portability build
and precision comparison. This patch does not supply or change graphics code.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def replace_once(text: str, old: str, new: str, name: str) -> str:
    if text.count(old) != 1:
        raise ValueError(f"{name}: expected exactly one original source block")
    return text.replace(old, new, 1)


def patched_sources(source: Path, max_surface_nodes: int, wake_capacity: int) -> dict[str, str]:
    if not 80 <= max_surface_nodes <= 2000:
        raise ValueError("this reviewed draft supports max surface nodes 80..2000")
    if not 3 <= wake_capacity <= 512:
        raise ValueError("this reviewed draft supports wake capacity 3..512")
    iqx = max_surface_nodes + 6
    if iqx + wake_capacity > 8 * iqx:
        raise ValueError("SNEW storage is insufficient for surface plus wake")

    names = ("XFOIL.INC", "xfoil.f", "xpanel.f", "xbl.f", "xoper.f", "xplots.f", "spline.f", "xsolve.f")
    data = {name: (source / name).read_text(encoding="latin1") for name in names}
    data["XFOIL.INC"] = replace_once(
        data["XFOIL.INC"],
        "      PARAMETER (IQX=500, IWX=36, IPX=5, ISX=2)",
        f"      PARAMETER (IQX={iqx}, IWX={wake_capacity}, IPX=5, ISX=2)",
        "primary capacity",
    )
    data["XFOIL.INC"] = replace_once(
        data["XFOIL.INC"],
        "      PARAMETER (IVX=IQX/2 + IWX + 50)",
        "C---- Allow either stagnation-side partition without BL overflow.\n"
        "      PARAMETER (IVX=IQX+IWX)",
        "boundary-layer capacity",
    )
    data["XFOIL.INC"] = replace_once(
        data["XFOIL.INC"],
        "      COMMON/CI04/ N,NB,NW,NPAN,IST,KIMAGE,",
        "C---- Requested wake nodes: zero retains original automatic rule.\n"
        "      COMMON/CIWN/ NWNODE\n"
        "      COMMON/CI04/ N,NB,NW,NPAN,IST,KIMAGE,",
        "wake request storage",
    )
    data["xfoil.f"] = replace_once(
        data["xfoil.f"],
        "      AWAKE = 0.0\n      AVISC = 0.0",
        "      AWAKE = 0.0\n      AVISC = 0.0\n      NWNODE = 0",
        "default automatic wake rule",
    )

    old_scratch = (
        "      EQUIVALENCE (VA(1,1,1), UNEW(1,1)) ,\n"
        "     &            (VB(1,1,1), QNEW(1)  )\n"
        "      EQUIVALENCE (VA(1,1,IVX), U_AC(1,1)) ,\n"
        "     &            (VB(1,1,IVX), Q_AC(1)  )"
    )
    data["xbl.f"] = replace_once(
        data["xbl.f"],
        old_scratch,
        "C---- Independent scratch avoids VA/VB overlap when IVX is enlarged.",
        "UPDATE scratch storage",
    )

    old_late_guard = (
        "      IBLMAX = MAX(IBLTE(1),IBLTE(2)) + NW\n"
        "      IF(IBLMAX.GT.IVX) THEN\n"
        "        WRITE(*,*) ' ***  BL array overflow.'\n"
        "        WRITE(*,*) ' ***  Increase IVX to at least', IBLMAX\n"
        "        STOP\n"
        "      ENDIF"
    )
    data["xpanel.f"] = replace_once(data["xpanel.f"], old_late_guard, "", "late IBLPAN guard")
    data["xpanel.f"] = replace_once(
        data["xpanel.f"],
        "      INCLUDE 'XFOIL.INC'\nC\nC---- top surface first",
        "      INCLUDE 'XFOIL.INC'\nC\n"
        "C---- Check both BL partitions before writing IPAN or VTI.\n"
        "      IBLMAX = MAX(IST+1,N-IST+1) + NW\n"
        "      IF(IBLMAX.GT.IVX) THEN\n"
        "        WRITE(*,*) ' ***  BL array overflow.'\n"
        "        WRITE(*,*) ' ***  Increase IVX to at least', IBLMAX\n"
        "        STOP 1\n"
        "      ENDIF\nC\nC---- top surface first",
        "early IBLPAN guard",
    )

    data["xpanel.f"] = replace_once(
        data["xpanel.f"],
        "C---- number of wake points\n      NW = N/8 + 2\n      IF(NW.GT.IWX) THEN",
        "C---- Zero preserves the original automatic wake-point rule.\n"
        "      NW = N/8 + 2\n"
        "      IF(NWNODE.NE.0) THEN\n"
        "        IF(NWNODE.LT.3 .OR. NWNODE.GT.IWX) THEN\n"
        "          WRITE(*,*) 'XYWAKE: Invalid explicit wake-node count.'\n"
        "          STOP 1\n"
        "        ENDIF\n"
        "        NW = NWNODE\n"
        "      ENDIF\n"
        "      IF(NW.GT.IWX) THEN",
        "independent wake count",
    )
    data["xoper.f"] = replace_once(
        data["xoper.f"],
        "     & /'   ITER     Change viscous-solution iteration limit'",
        "     & /'   ITER     Change viscous-solution iteration limit'\n"
        "     & /'   WN   i   Wake nodes (0=auto, otherwise 3..IWX)'",
        "wake command help",
    )
    data["xoper.f"] = replace_once(
        data["xoper.f"],
        "      ELSEIF(COMAND.EQ.'WAK') THEN",
        "      ELSEIF(COMAND.EQ.'WN  ') THEN\n"
        "C---- Require exactly one integer; do not silently clamp requests.\n"
        "        CALL STRIP(COMARG,NWNC)\n"
        "        NWSTART = 1\n"
        "        IF(COMARG(1:1).EQ.'+' .OR.\n"
        "     &     COMARG(1:1).EQ.'-') NWSTART = 2\n"
        "        IF(NWNC.LT.NWSTART) THEN\n"
        "          WRITE(*,*) 'WN: Expected one integer wake-node count.'\n"
        "          STOP 1\n"
        "        ENDIF\n"
        "        DO I=NWSTART,NWNC\n"
        "          IF(INDEX('0123456789',COMARG(I:I)).EQ.0) THEN\n"
        "            WRITE(*,*) 'WN: Expected one integer wake count.'\n"
        "            STOP 1\n"
        "          ENDIF\n"
        "        ENDDO\n"
        "        NINPUT = 2\n"
        "        CALL GETINT(COMARG,IINPUT,NINPUT,ERROR)\n"
        "        IF(ERROR .OR. NINPUT.NE.1) THEN\n"
        "          WRITE(*,*) 'WN: Expected one integer wake-node count.'\n"
        "          STOP 1\n"
        "        ENDIF\n"
        "        NWNEW = IINPUT(1)\n"
        "        IF(NWNEW.NE.0 .AND.\n"
        "     &     (NWNEW.LT.3 .OR. NWNEW.GT.IWX)) THEN\n"
        "          WRITE(*,*) 'WN: Count must be 0 or in 3..', IWX\n"
        "          STOP 1\n"
        "        ENDIF\n"
        "        IF(NWNEW.NE.NWNODE) THEN\n"
        "          NWNODE = NWNEW\n"
        "          LWAKE = .FALSE.\n"
        "          LIPAN = .FALSE.\n"
        "          LBLINI = .FALSE.\n"
        "          LVCONV = .FALSE.\n"
        "          LWDIJ = .FALSE.\n"
        "        ENDIF\n"
        "        WRITE(*,*) 'Requested wake nodes (0=auto):', NWNODE\n"
        "C\n"
        "      ELSEIF(COMAND.EQ.'WAK') THEN",
        "wake command and invalidation",
    )
    data["xplots.f"] = replace_once(
        data["xplots.f"],
        "        IF(S(I).GT.SLE .AND. S(I-1).LE.SLE) THEN\n"
        "         XOCM = 0.0\n"
        "         CALL NEWCOLOR(ICOL0)\n"
        "        ENDIF",
        "C---- Fortran logical AND need not short-circuit the S(I-1) read.\n"
        "        IF(I.GT.1) THEN\n"
        "          IF(S(I).GT.SLE .AND. S(I-1).LE.SLE) THEN\n"
        "            XOCM = 0.0\n"
        "            CALL NEWCOLOR(ICOL0)\n"
        "          ENDIF\n"
        "        ENDIF",
        "PANPLT leading-edge crossing bounds guard",
    )
    data["xplots.f"] = replace_once(
        data["xplots.f"],
        "      IF(LVISC) CALL CPDISP(N,X,Y,NX,NY,XOFA,YOFA,FACA,",
        "      IF(LVISC) CALL CPDISP(N+NW,X,Y,NX,NY,XOFA,YOFA,FACA,",
        "CPDISP surface-plus-wake dummy extent",
    )
    original_spline_limit = "      PARAMETER (NMAX=1000)"
    if data["spline.f"].count(original_spline_limit) != 2:
        raise ValueError("expected SPLINE and SPLIND original capacity declarations")
    data["spline.f"] = data["spline.f"].replace(
        original_spline_limit,
        "C---- Match the generated buffer-airfoil capacity (2*IQX).\n"
        f"      PARAMETER (NMAX={2 * iqx})",
    )
    data["xsolve.f"] = replace_once(
        data["xsolve.f"],
        "      PARAMETER (NVX=1000)",
        "C---- Match generated IQX, covering surface solve dimension N+1.\n"
        f"      PARAMETER (NVX={iqx})",
        "LUDCMP workspace capacity",
    )

    for name, text in data.items():
        for number, line in enumerate(text.splitlines(), 1):
            if len(line) > 72 and line[:1] not in ("C", "c", "*", "!") and line[72:].strip() and "!" not in line[:72]:
                raise ValueError(f"{name}:{number}: active source exceeds fixed column 72")
    return data


def apply_patch(source: Path, max_surface_nodes: int, wake_capacity: int) -> dict:
    # Finish every validation before the first source write.
    data = patched_sources(source, max_surface_nodes, wake_capacity)
    manifest = {"max_surface_nodes": max_surface_nodes, "wake_capacity": wake_capacity, "files": {}}
    for name, value in data.items():
        path = source / name
        before = path.read_bytes()
        after = value.encode("latin1")
        manifest["files"][name] = {"before_sha256": hashlib.sha256(before).hexdigest(), "after_sha256": hashlib.sha256(after).hexdigest()}
        path.write_bytes(after)
    return manifest


def patch_sources(source_root: Path) -> dict:
    """Apply the reviewed 1600-surface/512-wake configuration to archive root."""
    manifest = apply_patch(source_root / "src", 1600, 512)
    manifest["parameters"] = {"IQX": 1606, "IWX": 512, "IZX": 2118, "IVX": 2118, "IBX": 3212}
    manifest["wake_rule"] = "WN 0 retains original N/8+2 capped at IWX; WN 3..512 is explicit"
    manifest["scratch_storage"] = "UPDATE UNEW/U_AC/QNEW/Q_AC use independent local arrays"
    manifest["boundary_guard"] = "IBLPAN checks MAX(IST+1,N-IST+1)+NW before pointer writes"
    manifest["plot_bounds_guard"] = "PANPLT nests S(I-1) access inside IF(I.GT.1)"
    manifest["plot_wake_extent"] = "CPDISP caller supplies N+NW; its N argument only declares coordinate-array extents"
    manifest["local_capacity"] = {"SPLINE_NMAX": 3212, "SPLIND_NMAX": 3212, "LUDCMP_NVX": 1606}
    manifest["patch_revision"] = 2
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Extracted src directory, never the archive")
    parser.add_argument("--max-surface-nodes", type=int, default=1600)
    parser.add_argument("--wake-capacity", type=int, default=512)
    args = parser.parse_args()
    print(json.dumps(apply_patch(args.source, args.max_surface_nodes, args.wake_capacity), indent=2))
