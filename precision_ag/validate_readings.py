import csv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INPUT_CSV = BASE_DIR / "readings.csv"
CLEAN_CSV = BASE_DIR / "clean_readings.csv"
QUARANTINE_CSV = BASE_DIR / "quarantine_readings.csv"

REQUIRED_FIELDS = [
    "reading_id",
    "timestamp_utc",
    "zone_id",
    "sensor_type",
    "value",
    "unit",
    "control_mode",
    "irrigation_action",
    "status",
]

RANGE_RULES = {
    "air_temp": (-10.0, 60.0),
    "air_humidity": (0.0, 100.0),
    "soil_moisture": (0.0, 100.0),
    "water_ph": (0.0, 14.0),
    "water_ec": (0.0, 20.0),
    "flow_rate": (0.0, 50.0),
}


def main() -> None:
    with INPUT_CSV.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = list(reader.fieldnames or [])
        rows = list(reader)

    clean_rows = []
    quarantined_rows = []

    for row in rows:
        reasons = []
        for col in REQUIRED_FIELDS:
            if not (row.get(col) or "").strip():
                reasons.append(f"missing_{col}")

        sensor_type = (row.get("sensor_type") or "").strip()
        raw_val = (row.get("value") or "").strip()
        val = None
        try:
            val = float(raw_val)
        except ValueError:
            reasons.append("non_numeric_value")

        if val is not None and sensor_type in RANGE_RULES:
            lo, hi = RANGE_RULES[sensor_type]
            if not (lo <= val <= hi):
                reasons.append(f"out_of_range:{sensor_type}={val}")
        elif sensor_type and sensor_type not in RANGE_RULES:
            reasons.append(f"unknown_sensor_type:{sensor_type}")

        if (
            sensor_type == "flow_rate"
            and (row.get("irrigation_action") or "").strip() == "irrigate_on"
            and val == 0.0
        ):
            reasons.append("fault_no_flow_while_irrigating")

        if reasons:
            flagged = dict(row)
            flagged["quarantine_reason"] = ";".join(reasons)
            quarantined_rows.append(flagged)
        else:
            clean_rows.append(row)

    with CLEAN_CSV.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(clean_rows)

    with QUARANTINE_CSV.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames + ["quarantine_reason"])
        writer.writeheader()
        writer.writerows(quarantined_rows)

    assert len(rows) == len(clean_rows) + len(quarantined_rows), "Accounting mismatch!"
    print(f"Total={len(rows)} Clean={len(clean_rows)} Quarantined={len(quarantined_rows)}")


if __name__ == "__main__":
    main()
