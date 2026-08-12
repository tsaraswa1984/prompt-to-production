"""
UC-0C app.py — Ward Budget Growth Calculator
RICE-enforced MoM growth calculation script with single-ward/category scope enforcement,
mandatory null row flagging, and explicit formula exposure.
"""
import argparse
import csv
import sys

def load_dataset(input_path: str, target_ward: str, target_category: str):
    """Load dataset and filter for specific ward and category."""
    if not target_ward or target_ward.upper() == "ALL":
        raise ValueError("Refused: Aggregation across multiple wards is prohibited. Please specify a single target ward.")

    if not target_category or target_category.upper() == "ALL":
        raise ValueError("Refused: Aggregation across multiple categories is prohibited. Please specify a single target category.")

    rows = []
    with open(input_path, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            if r["ward"].strip() == target_ward.strip() and r["category"].strip() == target_category.strip():
                rows.append(r)

    # Sort rows chronologically by period
    rows.sort(key=lambda x: x["period"])
    return rows

def compute_growth(rows: list, growth_type: str) -> list:
    """Compute period-over-period growth for filtered rows."""
    if not growth_type or growth_type.upper() != "MOM":
        raise ValueError("Refused: --growth-type must be explicitly set to 'MoM'. Automatic assumption of growth formula is prohibited.")

    results = []
    prev_actual = None
    prev_period_was_null = False

    for row in rows:
        period = row["period"]
        ward = row["ward"]
        category = row["category"]
        budgeted = float(row["budgeted_amount"]) if row["budgeted_amount"] else 0.0
        actual_raw = row.get("actual_spend", "").strip()
        notes = row.get("notes", "").strip()

        if not actual_raw or actual_raw.upper() == "NULL":
            # Null actual spend row
            status = f"FLAGGED NULL: {notes}" if notes else "FLAGGED NULL"
            results.append({
                "period": period,
                "ward": ward,
                "category": category,
                "budgeted_amount": f"{budgeted:.1f}",
                "actual_spend": "NULL",
                "mom_growth_pct": "NULL",
                "formula_used": "Uncomputable (actual_spend is NULL)",
                "status_notes": status
            })
            prev_actual = None
            prev_period_was_null = True
            continue

        actual = float(actual_raw)

        if prev_period_was_null:
            # Baseline is missing due to prior period null
            results.append({
                "period": period,
                "ward": ward,
                "category": category,
                "budgeted_amount": f"{budgeted:.1f}",
                "actual_spend": f"{actual:.1f}",
                "mom_growth_pct": "NULL",
                "formula_used": "Uncomputable (prior period actual_spend is NULL)",
                "status_notes": "Uncomputable: Baseline t-1 spend is missing"
            })
        elif prev_actual is None:
            # First period in dataset
            results.append({
                "period": period,
                "ward": ward,
                "category": category,
                "budgeted_amount": f"{budgeted:.1f}",
                "actual_spend": f"{actual:.1f}",
                "mom_growth_pct": "N/A",
                "formula_used": "N/A (First period in series)",
                "status_notes": notes if notes else "Baseline initial period"
            })
        else:
            # Valid calculation
            mom_pct = ((actual - prev_actual) / prev_actual) * 100.0
            sign = "+" if mom_pct > 0 else ""
            formula_str = f"(({actual:.1f} - {prev_actual:.1f}) / {prev_actual:.1f}) * 100"
            results.append({
                "period": period,
                "ward": ward,
                "category": category,
                "budgeted_amount": f"{budgeted:.1f}",
                "actual_spend": f"{actual:.1f}",
                "mom_growth_pct": f"{sign}{mom_pct:.1f}%",
                "formula_used": formula_str,
                "status_notes": notes
            })

        prev_actual = actual
        prev_period_was_null = False

    return results

def main():
    parser = argparse.ArgumentParser(description="UC-0C Ward Budget MoM Growth Calculator")
    parser.add_argument("--input",       required=True, help="Path to ward_budget.csv")
    parser.add_argument("--ward",        required=True, help="Ward name (e.g. 'Ward 1 – Kasba')")
    parser.add_argument("--category",    required=True, help="Category name (e.g. 'Roads & Pothole Repair')")
    parser.add_argument("--growth-type", required=True, help="Growth calculation type (must be 'MoM')")
    parser.add_argument("--output",      required=True, help="Output CSV path")
    args = parser.parse_args()

    try:
        filtered_rows = load_dataset(args.input, args.ward, args.category)
        growth_results = compute_growth(filtered_rows, args.growth_type)
    except Exception as e:
        print(f"Error: {str(e)}", file=sys.stderr)
        sys.exit(1)

    fieldnames = [
        "period", "ward", "category", "budgeted_amount", "actual_spend",
        "mom_growth_pct", "formula_used", "status_notes"
    ]

    with open(args.output, mode="w", encoding="utf-8", newline="") as outfile:
        writer = csv.DictWriter(outfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(growth_results)

    print(f"Done. Growth analysis written to {args.output}")

if __name__ == "__main__":
    main()
