import csv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INPUT_CSV = BASE_DIR / "trials.csv"
CLEAN_CSV = BASE_DIR / "clean_trials.csv"
QUARANTINE_CSV = BASE_DIR / "quarantine_trials.csv"

REQUIRED_FIELDS = [
    "trial_id",
    "date",
    "crop",
    "system_type",
    "substrate_or_media",
    "compost_or_amendment",
    "pest_control_note",
    "watering_interval_days",
    "electrical_treatment",
    "source_ref",
]

ALLOWED_SYSTEMS = {
    "container",
    "raised_bed",
    "grow_bag",
    "terrace_bucket",
    "hydroponic",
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

        system_type = (row.get("system_type") or "").strip()
        if system_type and system_type not in ALLOWED_SYSTEMS:
            reasons.append(f"unknown_system_type:{system_type}")

        interval_raw = (row.get("watering_interval_days") or "").strip()
        try:
            interval_val = float(interval_raw)
            if interval_val <= 0:
                reasons.append("non_positive_watering_interval")
        except ValueError:
            reasons.append("invalid_watering_interval")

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

    q_fields = fieldnames + ["quarantine_reason"]
    with QUARANTINE_CSV.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=q_fields)
        writer.writeheader()
        writer.writerows(quarantined_rows)

    assert len(rows) == len(clean_rows) + len(quarantined_rows), "Accounting mismatch!"
    print(f"Total={len(rows)} Clean={len(clean_rows)} Quarantined={len(quarantined_rows)}")


if __name__ == "__main__":
    main()
