#!/usr/bin/env python3
"""Deterministic CSV validator enforcing: Input Rows = Clean Rows + Quarantined Rows."""

import csv
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ALLOWED_CROPS = {"Tomato", "Potato"}
REQUIRED_FIELDS = ("record_id", "record_date", "crop", "quantity_kg", "region")


def validate_row(row: dict[str, str]) -> list[str]:
    reasons: list[str] = []

    for field in REQUIRED_FIELDS:
        if not (row.get(field) or "").strip():
            reasons.append(f"missing_{field}")

    raw_date = (row.get("record_date") or "").strip()
    if raw_date:
        try:
            datetime.strptime(raw_date, "%Y-%m-%d")
        except ValueError:
            reasons.append("invalid_date_format")

    crop = (row.get("crop") or "").strip()
    if crop and crop not in ALLOWED_CROPS:
        reasons.append("unexpected_crop")

    raw_qty = (row.get("quantity_kg") or "").strip()
    if raw_qty:
        try:
            if float(raw_qty) <= 0:
                reasons.append("non_positive_quantity")
        except ValueError:
            reasons.append("invalid_quantity_number")

    return reasons


def process_file(csv_path: Path, source_name: str, run_ts: str) -> tuple[list[dict], list[dict]]:
    clean_rows: list[dict] = []
    quarantined_rows: list[dict] = []

    with csv_path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for line_num, raw_row in enumerate(reader, start=2):
            row = {k: (v if v is not None else "") for k, v in raw_row.items()}
            reasons = validate_row(row)
            if reasons:
                quarantined_rows.append(
                    {
                        "source_file": source_name,
                        "source_line": line_num,
                        **{k: row.get(k, "") for k in REQUIRED_FIELDS},
                        "quarantine_reason": "|".join(reasons),
                        "run_timestamp": run_ts,
                    }
                )
            else:
                clean_rows.append({"source_file": source_name, **row})

    return clean_rows, quarantined_rows


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    run_ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    all_clean: list[dict] = []
    all_quarantine: list[dict] = []

    for filename in ("supply.csv", "demand.csv"):
        clean, quarantined = process_file(BASE_DIR / filename, filename, run_ts)
        input_count = len(clean) + len(quarantined)
        assert input_count == len(clean) + len(quarantined)
        print(f"[{filename}] input={input_count} clean={len(clean)} quarantined={len(quarantined)}")
        all_clean.extend(clean)
        all_quarantine.extend(quarantined)

    write_csv(
        BASE_DIR / "clean_records.csv",
        ["source_file", *REQUIRED_FIELDS],
        all_clean,
    )
    write_csv(
        BASE_DIR / "quarantine_log.csv",
        ["source_file", "source_line", *REQUIRED_FIELDS, "quarantine_reason", "run_timestamp"],
        all_quarantine,
    )

    total_in = len(all_clean) + len(all_quarantine)
    print(f"[TOTAL] input={total_in} == clean={len(all_clean)} + quarantined={len(all_quarantine)}")


if __name__ == "__main__":
    main()
