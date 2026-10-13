"""Command-line entry point for the first capstone build."""

import argparse
import json
import sys
from pathlib import Path

from .geometry import dat_text
from .pilot import run_pilot
from .study import run_study
from .diagnostics import run_initialization_study
from .panelstudy import run_panel_study


def main() -> int:
    parser = argparse.ArgumentParser(description="Capstone airfoil geometry and XFOIL pilot")
    commands = parser.add_subparsers(dest="command", required=True)
    geometry = commands.add_parser("geometry", help="print a finite-TE NACA airfoil coordinate file")
    geometry.add_argument("code", help="four-digit NACA designation, e.g. 2412")
    pilot = commands.add_parser("pilot", help="run the configured XFOIL pilot in a new output directory")
    pilot.add_argument("--config", type=Path, default=Path("configs/pilot.json"))
    pilot.add_argument("--xfoil", type=Path, default=Path("tools/xfoil/xfoil.exe"))
    pilot.add_argument("--output", type=Path, required=True)
    study = commands.add_parser("study", help="run three panel levels and separate coordinate/iteration checks")
    study.add_argument("--config", type=Path, default=Path("configs/verification-grid.json"))
    study.add_argument("--xfoil", type=Path, default=Path("tools/xfoil/xfoil.exe"))
    study.add_argument("--output", type=Path, required=True)
    diagnostic = commands.add_parser("diagnose", help="compare cold and gradual angle initialization on 13 diagnostic cases")
    diagnostic.add_argument("--xfoil", type=Path, default=Path("tools/xfoil/xfoil.exe"))
    diagnostic.add_argument("--output", type=Path, required=True)
    panel_study = commands.add_parser("panel-study", help="compare fixed front-panel density redistributions on 13 diagnostic cases")
    panel_study.add_argument("--xfoil", type=Path, default=Path("tools/xfoil/xfoil.exe"))
    panel_study.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == "geometry":
            print(dat_text(args.code), end="")
        elif args.command == "diagnose":
            print(json.dumps(run_initialization_study(args.xfoil, args.output), indent=2))
        elif args.command == "panel-study":
            print(json.dumps(run_panel_study(args.xfoil, args.output), indent=2))
        else:
            config = json.loads(args.config.read_text(encoding="utf-8"))
            runner = run_study if args.command == "study" else run_pilot
            print(json.dumps(runner(config, args.xfoil, args.output), indent=2))
    except (ValueError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
