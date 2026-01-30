"""
addie_csv_pipeline.py

ETL pipeline for a simple expenses CSV.

Source: data/raw/addie_expenses.csv
Sink:   data/processed/addie_expense_summary.txt
"""

from __future__ import annotations

import csv
import logging
from pathlib import Path


def extract_expenses(*, file_path: Path) -> list[dict[str, str]]:
    """E: Read raw CSV into a list of dict rows."""
    if not file_path.exists():
        raise FileNotFoundError(f"Missing input file: {file_path}")

    with file_path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        required = {"date", "category", "amount"}
        if reader.fieldnames is None or not required.issubset(set(reader.fieldnames)):
            raise KeyError(f"CSV must include {sorted(required)}. Found: {reader.fieldnames}")
        return [row for row in reader]


def transform_expense_summary(*, rows: list[dict[str, str]]) -> dict[str, float]:
    """T: Summarize totals by category and compute net total."""
    totals: dict[str, float] = {}
    net_total = 0.0

    for row in rows:
        category = (row.get("category") or "").strip().lower()
        amount_str = (row.get("amount") or "").strip()
        if not category or not amount_str:
            continue
        try:
            amount = float(amount_str)
        except ValueError:
            continue

        totals[category] = totals.get(category, 0.0) + amount
        net_total += amount

    totals["net_total"] = net_total
    return totals


def load_summary_report(*, summary: dict[str, float], out_path: Path) -> None:
    """L: Write summary results to a processed text file."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        f.write("Expense Summary Report (Addie)\n")
        f.write("=" * 40 + "\n\n")
        for key in sorted(summary.keys()):
            f.write(f"{key}: {summary[key]:.2f}\n")


def run_pipeline(*, raw_dir: Path, processed_dir: Path, logger: logging.Logger) -> Path:
    """Run the full ETL pipeline and return the output path."""
    logger.info("Addie CSV Pipeline: START")

    input_file = raw_dir / "addie_expenses.csv"
    output_file = processed_dir / "addie_expense_summary.txt"

    rows = extract_expenses(file_path=input_file)
    summary = transform_expense_summary(rows=rows)
    load_summary_report(summary=summary, out_path=output_file)

    logger.info("Addie CSV Pipeline: wrote %s", output_file)
    logger.info("Addie CSV Pipeline: END")
    return output_file
