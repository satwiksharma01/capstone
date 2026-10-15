"""Measure saved mesh/flow diagnostics; these are not numerical error bounds."""

import math
import re
from pathlib import Path

from capstone.flow import FIELDS, parse_surface_exports, summarize_surface


def _finite_rows(lines, columns):
    rows = [[float(value.replace("D", "E")) for value in line.split()] for line in lines]
    if any(len(row) != columns or not all(math.isfinite(value) for value in row) for row in rows):
        raise ValueError("Malformed or nonfinite export row.")
    return rows


def _spacing(points):
    return [math.dist(a, b) for a, b in zip(points, points[1:])]


def measure_exports(case_dir: Path, surface_nodes: int, wake_nodes: int, point: dict) -> dict:
    """Validate exact export counts and retain separate surface and wake metrics.

    Coordinates and arclength use the saved solver geometry units. Transition
    diagnostics are explicitly raw-x proxies because saved transition positions
    use an unavailable fitted-chord transform. Signed Ue defines side/flow order.
    Missing transition positions and unavailable adjacent-node metrics remain null.
    """
    if any(type(count) is not int or count < 1 for count in (surface_nodes, wake_nodes)):
        raise ValueError("Surface and wake counts must be positive integers.")
    case_dir = Path(case_dir)
    try:
        boundary_layer = (case_dir / "boundary_layer.txt").read_text(encoding="utf-8")
        pressure = (case_dir / "pressure.txt").read_text(encoding="utf-8")
        surface_text = (case_dir / "surface.txt").read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        raise ValueError(f"Missing or unreadable mesh export: {error}") from error
    dump_lines = [line.strip() for line in boundary_layer.splitlines() if line.strip()]
    if len(dump_lines) != 1 + surface_nodes + wake_nodes:
        raise ValueError("Boundary-layer surface/wake count mismatch.")
    surface = parse_surface_exports(boundary_layer, pressure, surface_nodes)
    wake_values = _finite_rows(dump_lines[1 + surface_nodes:], len(dump_lines[0].lstrip("# ").split()))
    wake = [dict(zip(FIELDS, values[:8])) for values in wake_values]
    # XYWAKE assigns S(N+1)=S(N), despite its physical first-point offset.
    if wake[0]["s"] < surface[-1]["s"] or any(b["s"] <= a["s"] for a, b in zip(wake, wake[1:])):
        raise ValueError("Wake arclength must not precede the surface and must increase within the wake.")
    if any(row["cf"] != 0 for row in wake):
        raise ValueError("Wake records must have zero Cf.")
    surface_xy = _finite_rows([line for line in surface_text.splitlines() if line.strip()], 2)
    if len(surface_xy) != surface_nodes:
        raise ValueError("PSAV surface count mismatch.")
    # PSAV is 2F12.6; DUMP x/y are F9.5. Allow their combined rounding only.
    if any(abs(row[axis] - xy[index]) > 5.5e-6 + 1e-15
           for row, xy in zip(surface, surface_xy) for index, axis in enumerate(("x", "y"))):
        raise ValueError("PSAV and DUMP surface coordinates mismatch.")
    surface_spacing = _spacing(surface_xy)
    wake_spacing = _spacing([(row["x"], row["y"]) for row in wake])
    loaded_chord = None
    log_path = case_dir / "solver.log"
    if log_path.is_file():
        chord_tokens = re.findall(r"\bChord\s*=\s*(\S+)", log_path.read_text(encoding="utf-8", errors="replace"))
        if chord_tokens:
            loaded_chord = float(chord_tokens[-1].replace("D", "E"))
            if not math.isfinite(loaded_chord) or loaded_chord <= 0:
                raise ValueError("Malformed printed LOAD chord.")
    windows = {
        "width_raw_x": .03, "coordinate_state": "unresolved_fitted_chord_transform",
        "interpretation": "Saved transition positions are chord-projected normalized XOCTR, while DUMP x is raw. These nominal raw-x windows are diagnostic proxies, not exact post-transition chord windows; the operative fitted-chord transform is unavailable.",
    }
    for name, key in (("upper", "Top_Xtr"), ("lower", "Bot_Xtr")):
        transition_x = point.get(key)
        if transition_x is None:
            summary = {field: None for field in summarize_surface([])[name]}
            windows[name] = {"transition_x_over_chord": None, "raw_x_proxy_range": None, **summary}
            continue
        if type(transition_x) not in (int, float) or not math.isfinite(transition_x) or not 0 <= transition_x <= 1:
            raise ValueError("Saved transition x must be finite and in [0, 1].")
        end = transition_x + .03
        selected = [row for row in surface if transition_x <= row["x"] <= end]
        summary = summarize_surface(selected)[name]
        sign = 1 if name == "upper" else -1
        side = sorted((row for row in surface if sign * row["ue"] > 0),
                      key=lambda row: row["s"], reverse=sign == 1)
        # Filter original flow-adjacent pairs; selected nodes may form disjoint blocks.
        pairs = [summarize_surface([a, b])[name] for a, b in zip(side, side[1:])
                 if transition_x <= a["x"] <= end and transition_x <= b["x"] <= end]
        for value, location in (("max_velocity_step", "velocity_step_x"), ("max_hk_drop", "hk_drop_x")):
            worst = max(pairs, key=lambda pair: pair[value]) if pairs else None
            summary[value] = worst[value] if worst else None
            summary[location] = worst[location] if worst else None
        windows[name] = {"transition_x_over_chord": transition_x, "raw_x_proxy_range": [transition_x, end],
                         **summary}
    return {
        "surface": {"nodes": len(surface),
                    "spacing_xy_min": min(surface_spacing) if surface_spacing else None,
                    "spacing_xy_max": max(surface_spacing) if surface_spacing else None,
                    "terminal_panel_xy_mean": (surface_spacing[0] + surface_spacing[-1]) / 2 if surface_spacing else None},
        "wake": {"nodes": len(wake), "first_spacing_xy": wake_spacing[0] if wake_spacing else None,
                 "spacing_xy_min": min(wake_spacing) if wake_spacing else None,
                 "spacing_xy_max": max(wake_spacing) if wake_spacing else None,
                 "first_spacing_s": wake[1]["s"] - wake[0]["s"] if len(wake) > 1 else None,
                 "length_s": wake[-1]["s"] - wake[0]["s"] if len(wake) > 1 else None,
                 "start_s": wake[0]["s"],
                 "endpoint": {key: wake[-1][key] for key in ("s", "x", "y")},
                 "nominal_length_chords": 1.0,
                 "loaded_chord_printed": loaded_chord, "target_length_s": None, "length_residual_s": None,
                 "length_target_reason": "Operative post-paneling CHORD not exported; LOAD chord is historical.",
                 "nominal_length_interpretation": "WAKLEN=1 targets a wake s span of one operative chord; endpoint x need not equal 2. The first wake point is offset physically, but S(N+1)=S(N)."},
        "flow": summarize_surface(surface),
        "transition_window_proxy": windows,
        "export_rounding": {
            "psav_xy_decimal_places": 6, "dump_s_xy_ue_decimal_places": 5,
            "dump_hk_decimal_places": 3, "polar_CL_decimal_places": 4, "polar_CD_decimal_places": 5,
            "dump_s_difference_radius": 1e-5, "dump_ue_difference_radius": 1e-5,
            "dump_hk_difference_radius": .001,
            "dump_xy_distance_radius": math.sqrt(2) * 1e-5,
            "psav_xy_distance_radius": math.sqrt(2) * 1e-6,
            "interpretation": "Conservative saved-output rounding radii only. Printed zero or tied differences do not establish actual zero or ordering; solver numerical and physical-model uncertainties remain unresolved."},
    }
