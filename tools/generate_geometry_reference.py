"""Separate decimal evaluation of source equations; never imports production geometry."""

import csv
from decimal import Decimal, localcontext
from pathlib import Path


with localcontext() as context:
    context.prec = 70
    rows = []
    for code in ["0012", "2412", "4415", "6618"]:
        m, p, t = Decimal(code[0]) / 100, Decimal(code[1]) / 10, Decimal(code[2:]) / 100
        for station in ["0", ".25", ".5", ".75", "1"]:
            x = Decimal(station)
            yt = t * (Decimal("1.4845") * x.sqrt() + x * (Decimal("-.630") + x * (
                Decimal("-1.758") + x * (Decimal("1.4215") + x * Decimal("-.5075")))))
            if not m:
                yc = slope = Decimal(0)
            elif x <= p:
                yc = m * (1 - (1 - x / p)**2)
                slope = 2 * m * (p - x) / p**2
            else:
                yc = m * (1 - ((x - p) / (1 - p))**2)
                slope = 2 * m * (p - x) / (1 - p)**2
            norm = (1 + slope**2).sqrt()
            rows.append({"designation": code, "x_station": str(x), "xu": str(x - yt * slope / norm),
                         "yu": str(yc + yt / norm), "xl": str(x + yt * slope / norm), "yl": str(yc - yt / norm)})
    assert len(rows) == 20 and Decimal(rows[4]["yu"]) == Decimal(".00126")
    output = Path(__file__).resolve().parents[1] / "tests/fixtures/naca4_decimal_reference.csv"
    with output.open("w", newline="", encoding="ascii") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
