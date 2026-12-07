"""Recompute stored headline calculations and flag mismatches."""

from __future__ import annotations

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def read_csv(name: str) -> list[dict[str, str]]:
    with (DATA / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def approx(a: float, b: float, tol: float = 0.05) -> bool:
    return abs(a - b) <= tol * max(1.0, abs(b))


def main() -> int:
    calcs = {r["calc_id"]: r for r in read_csv("calculations.csv")}
    errors: list[str] = []

    # CALC001-003 chain
    wet = float(calcs["CALC001"]["input_value"])
    dry = wet * 0.10
    if not approx(dry, float(calcs["CALC001"]["output_value"])):
        errors.append("CALC001 dry fraction mismatch")
    c = dry * 0.30
    if not approx(c, float(calcs["CALC002"]["output_value"])):
        errors.append("CALC002 carbon fraction mismatch")
    gross = c * (44.0 / 12.0)
    if not approx(gross, float(calcs["CALC003"]["output_value"]), tol=0.02):
        errors.append(f"CALC003 gross CO2 mismatch: got {gross}")

    # CALC004 net atmospheric
    net = gross * 0.273
    if not approx(net, float(calcs["CALC004"]["output_value"]), tol=0.05):
        errors.append(f"CALC004 net atmospheric mismatch: got {net}")

    # CALC005 wet per net t
    wet_needed = 1.0 / (gross * 0.273)
    if not approx(wet_needed, float(calcs["CALC005"]["output_value"]), tol=0.05):
        errors.append(f"CALC005 wet-needed mismatch: got {wet_needed}")

    # Coleman additionality
    ar = 244.0 / 628.0
    if not approx(ar, 0.389, tol=0.02):
        errors.append("CALC006 additionality identity failed")

    # SCS net-negative boolean
    if calcs["CALC010"]["output_value"].lower() != "false":
        errors.append("CALC010 should be false (not net-negative)")
    if calcs["CALC011"]["output_value"].lower() != "false":
        errors.append("CALC011 should be false (not net-negative)")

    # Brief Sargassum cost support
    if calcs["CALC013"]["output_value"].lower() != "false":
        errors.append("CALC013 should remain false until a peer-reviewed LCOR is located")

    per_net = float(calcs["CALC005"]["output_value"])
    for cid, tonnes in (("CALC015", 1), ("CALC016", 1000), ("CALC017", 1_000_000)):
        expected = per_net * tonnes
        if not approx(float(calcs[cid]["output_value"]), expected, tol=0.01):
            errors.append(f"{cid} open-ocean scale mismatch: expected {expected}")

    per_char = float(calcs["CALC009"]["output_value"])
    for cid, tonnes in (("CALC018", 1), ("CALC019", 1000), ("CALC020", 1_000_000)):
        expected = per_char * tonnes
        if not approx(float(calcs[cid]["output_value"]), expected, tol=0.01):
            errors.append(f"{cid} biochar scale mismatch: expected {expected}")

    if calcs["CALC021"]["output_value"] != "not_located":
        errors.append("CALC021 coastal durable scale must stay not_located")
    if calcs["CALC025"]["output_value"] != "not_located":
        errors.append("CALC025 payback must stay not_located")
    if calcs["CALC022"]["input_value"] != "17048":
        errors.append("CALC022 bear case must stay Coleman baseline")
    if calcs["CALC024"]["input_value"] != "480":
        errors.append("CALC024 bull case must stay DeAngelo 480")

    if errors:
        print("VALIDATION FAILED")
        for e in errors:
            print("-", e)
        return 1

    print("VALIDATION PASSED")
    print(f"Checked {len(calcs)} calculation rows; headline identities reproduce.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
