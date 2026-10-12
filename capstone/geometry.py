"""NACA four-digit sections, cosine spacing and a finite trailing edge.

Equations: NASA TM-4741; https://www.pdas.com/naca456thick4.html
"""

import math
import re


def canonical_code(code: str) -> str:
    if not isinstance(code, str) or not re.fullmatch(r"[0-9]{4}", code):
        raise ValueError("Use a four-digit NACA designation, for example 2412.")
    m, p, t = int(code[0]), int(code[1]), int(code[2:])
    if m > 6 or not 8 <= t <= 18 or (m and not 2 <= p <= 6):
        raise ValueError("Study bounds: camber 0–6%, camber position 20–60%, thickness 8–18%.")
    return code if m else "00" + code[2:]


def parameters(code: str) -> tuple[float, float, float]:
    code = canonical_code(code)
    return int(code[0]) / 100, int(code[1]) / 10, int(code[2:]) / 100


def coordinates(code: str, points_per_side: int = 81) -> list[tuple[float, float]]:
    if type(points_per_side) is not int or not 3 <= points_per_side <= 201:
        raise ValueError("points_per_side must be an integer between 3 and 201.")
    m, p, t = parameters(code)
    upper, lower = [], []
    for i in range(points_per_side):
        x = (1 - math.cos(math.pi * i / (points_per_side - 1))) / 2
        yt = 5 * t * (0.2969 * math.sqrt(x) - 0.1260 * x - 0.3516 * x**2
                      + 0.2843 * x**3 - 0.1015 * x**4)
        yc, slope = 0.0, 0.0
        if m:
            if x < p:
                yc = m / p**2 * (2 * p * x - x**2)
                slope = 2 * m / p**2 * (p - x)
            else:
                yc = m / (1 - p)**2 * (1 - 2 * p + 2 * p * x - x**2)
                slope = 2 * m / (1 - p)**2 * (p - x)
        theta = math.atan(slope)
        upper.append((x - yt * math.sin(theta), yc + yt * math.cos(theta)))
        lower.append((x + yt * math.sin(theta), yc - yt * math.cos(theta)))
    return list(reversed(upper)) + lower[1:]


def dat_text(code: str, points_per_side: int = 81) -> str:
    code = canonical_code(code)
    rows = [f"NACA {code}"]
    rows.extend(f"{x:.10f} {y:.10f}" for x, y in coordinates(code, points_per_side))
    return "\n".join(rows) + "\n"
