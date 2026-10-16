"""Correct the exact archived window query when no graphics window is active."""

import hashlib
from pathlib import Path


ORIGINAL_SHA256 = '86e3cb017f26a1afc61ded7a130092abc5f4cf040a459ffa7d5f6cdeead96455'
ORIGINAL_ROUTINE = ("      subroutine GETWINSIZE(XSIZE,YSIZE)\n"
                    "C...Returns current size of graphics window in absolute (page) units\n"
                    "      include 'pltlib.inc'\nC\n"
                    "      XSIZE = float(GX_SIZ) / G_SCALE\n"
                    "      YSIZE = float(GY_SIZ) / G_SCALE\n"
                    "      return\n      end\n")
FIXED_ROUTINE = ("      subroutine GETWINSIZE(XSIZE,YSIZE)\n"
                 "C...Returns graphics window size, or page size without graphics.\n"
                 "      include 'pltlib.inc'\nC\n"
                 "      if(LGW_GEN) then\n"
                 "        XSIZE = float(GX_SIZ) / G_SCALE\n"
                 "        YSIZE = float(GY_SIZ) / G_SCALE\n"
                 "      else\n"
                 "C...PLOPEN sets page dimensions even when gw_init is not called.\n"
                 "        XSIZE = X_PAGE\n"
                 "        YSIZE = Y_PAGE\n"
                 "      endif\n"
                 "      return\n      end\n")


def patched_source(original):
    if hashlib.sha256(original).hexdigest() != ORIGINAL_SHA256:
        raise ValueError('Plotting source SHA256 does not match the pinned archive.')
    newline = '\r\n' if b'\r\n' in original else '\n'
    old = ORIGINAL_ROUTINE.replace('\n', newline).encode('ascii')
    new = FIXED_ROUTINE.replace('\n', newline).encode('ascii')
    if original.count(old) != 1:
        raise ValueError('Expected exactly one original GETWINSIZE routine.')
    return original.replace(old, new, 1)


def patch_sources(root):
    path = Path(root) / 'plotlib/plt_base.f'
    before = path.read_bytes()
    after = patched_source(before)
    path.write_bytes(after)
    return {'patch_revision': 1,
            'behavior': 'GETWINSIZE uses initialized page size when LGW_GEN is false; graphics conversion unchanged',
            'files': {'plotlib/plt_base.f': {'before_sha256': hashlib.sha256(before).hexdigest(),
                                            'after_sha256': hashlib.sha256(after).hexdigest()}}}
