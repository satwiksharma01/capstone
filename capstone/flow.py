"""Read XFOIL surface diagnostics; these values never supply regression labels."""

import math


FIELDS = ["s", "x", "y", "ue", "dstar", "theta", "cf", "hk"]


def parse_boundary_layer(text: str, surface_nodes: int) -> list[dict]:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    expected = ["s", "x", "y", "Ue/Vinf", "Dstar", "Theta", "Cf", "H"]
    if not lines or lines[0].lstrip("# ").split() not in (expected, expected + ["CD", "CT"]):
        raise ValueError("Unrecognized XFOIL boundary-layer columns.")
    if type(surface_nodes) is not int or surface_nodes < 1 or len(lines) - 1 < surface_nodes:
        raise ValueError("Missing requested surface nodes.")
    columns = len(lines[0].lstrip("# ").split())
    rows = []
    # Surface nodes precede wake rows; never mix wake and surface diagnostics.
    for line in lines[1:surface_nodes + 1]:
        values = [float(v.replace("D", "E")) for v in line.split()]
        if len(values) != columns or not all(math.isfinite(v) for v in values):
            raise ValueError("Malformed or nonfinite boundary-layer surface row.")
        rows.append(dict(zip(FIELDS, values[:8])))
    if any(b["s"] <= a["s"] for a, b in zip(rows, rows[1:])):
        raise ValueError("Surface arclength must increase along the contour.")
    return rows


def parse_surface_exports(boundary_layer: str, pressure: str, surface_nodes: int) -> list[dict]:
    lines = pressure.splitlines()
    header = next((i for i, line in enumerate(lines) if line.lstrip("# ").split() == ["x", "y", "Cp"]), None)
    if header is None:
        raise ValueError("Unrecognized pressure-export columns.")
    cp = [[float(v) for v in line.split()] for line in lines[header + 1:] if line.strip()]
    if len(cp) != surface_nodes or any(len(r) != 3 or not all(math.isfinite(v) for v in r) for r in cp):
        raise ValueError("Pressure-export surface count or values mismatch.")
    rows = parse_boundary_layer(boundary_layer, surface_nodes)
    if any([r["x"], r["y"]] != p[:2] for r, p in zip(rows, cp)):
        raise ValueError("Pressure and boundary-layer coordinates mismatch.")
    return rows


def summarize_surface(rows: list[dict]) -> dict:
    result = {}
    for name, sign in (("upper", 1), ("lower", -1)):
        # XFOIL's GAM/Ue sign defines boundary-layer side; contour and flow orders differ.
        side = sorted((r for r in rows if sign * r["ue"] > 0), key=lambda r: r["s"], reverse=sign == 1)
        pairs = list(zip(side, side[1:]))
        velocity = lambda p: abs(abs(p[1]["ue"]) - abs(p[0]["ue"]))
        hk_drop = lambda p: p[0]["hk"] - p[1]["hk"]
        worst_u = max(pairs, key=velocity) if pairs else None
        worst_h = max(pairs, key=hk_drop) if pairs else None
        result[name] = {"surface_nodes": len(side), "negative_cf_nodes": sum(r["cf"] < 0 for r in side),
                        "max_velocity_step": velocity(worst_u) if worst_u else None,
                        "velocity_step_x": [r["x"] for r in worst_u] if worst_u else None,
                        "max_hk_drop": hk_drop(worst_h) if worst_h else None,
                        "hk_drop_x": [r["x"] for r in worst_h] if worst_h else None}
    return result
