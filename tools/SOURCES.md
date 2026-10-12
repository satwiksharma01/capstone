# Solver and geometry provenance

Downloaded 2026-10-12 from the [official MIT XFOIL distribution](https://web.mit.edu/drela/Public/web/xfoil/).

| Item | Source | SHA-256 |
| --- | --- | --- |
| Windows XFOIL 6.99 archive | [XFOIL6.99.zip](https://web.mit.edu/drela/Public/web/xfoil/XFOIL6.99.zip) | `E13E8FE5CC38D8AC2626E9D3B17643BDCFAA63791619F042AFDAA7CD103BCB08` |
| `xfoil.exe` extracted from that archive | Same archive | `C17342F84AE260C2B11A74CD0E2FB8189A5F8954C6BB7A8467A0F27055C7FAEA` |

Local binary: `tools/xfoil/xfoil.exe`. The accompanying `Xfoil699src.zip` is kept beside it. These downloaded artifacts are excluded from Git. XFOIL is by Mark Drela and Harold Youngren and is distributed under the GNU General Public License; consult its bundled source and [official licensing statement](https://web.mit.edu/drela/Public/web/xfoil/) before redistribution. This project has not selected a license for its own code.

Protocol references: [XFOIL user guide](https://web.mit.edu/drela/Public/web/xfoil/xfoil_doc.txt), [example sessions](https://web.mit.edu/drela/Public/web/xfoil/sessions.txt), and [version notes](https://web.mit.edu/drela/Public/web/xfoil/version_notes.txt). Converged viscous points are saved to polar accumulation files; printed iteration estimates are not accepted labels. Results here use the official 6.99 Windows binary, not a claim of the latest source revision.

Geometry follows [NASA TM-4741](https://ntrs.nasa.gov/citations/19970008124) and the [PDAS four-digit thickness formulation](https://www.pdas.com/naca456thick4.html), including the finite-trailing-edge coefficient −0.1015. Geometry generation is original Python code, not a copied solver implementation.
