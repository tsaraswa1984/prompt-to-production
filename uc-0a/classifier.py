"""
UC-0A — Complaint Classifier
RICE-enforced Civic Complaint Classification script.
Categories, priorities, reason citations, and flags are assigned deterministically based on RICE rules.
"""
import argparse
import csv
import re

SEVERITY_KEYWORDS = [
    "injury", "injured", "child", "children", "school", "hospital", "hospitalised",
    "hospitalized", "ambulance", "fire", "hazard", "hazards", "fell", "collapse", "collapsed"
]

ALLOWED_CATEGORIES = [
    "Pothole", "Flooding", "Streetlight", "Waste", "Noise",
    "Road Damage", "Heritage Damage", "Heat Hazard", "Drain Blockage", "Other"
]

def classify_complaint(row: dict) -> dict:
    """
    Classify a single complaint row.
    Returns: dict with keys: complaint_id, category, priority, reason, flag
    """
    complaint_id = row.get("complaint_id", "").strip()
    description = row.get("description", "").strip()

    if not description:
        return {
            "complaint_id": complaint_id,
            "category": "Other",
            "priority": "Standard",
            "reason": "Missing or empty complaint description.",
            "flag": "NEEDS_REVIEW"
        }

    desc_lower = description.lower()

    # 1. Determine Priority via Severity Triggers
    has_severity = False
    triggered_keyword = ""
    for kw in SEVERITY_KEYWORDS:
        if re.search(r'\b' + re.escape(kw) + r'\b', desc_lower) or kw in desc_lower:
            has_severity = True
            triggered_keyword = kw
            break

    if has_severity:
        priority = "Urgent"
    elif any(k in desc_lower for k in ["music", "wedding", "amplifiers", "2am", "11pm", "midnight", "supermarket delivery"]):
        priority = "Low"
    else:
        priority = "Standard"

    # 2. Determine Category
    category = "Other"
    flag = ""

    # Category heuristic rules
    if any(k in desc_lower for k in ["heritage", "historic", "museum", "ancient", "step well", "stepwell"]):
        if any(k in desc_lower for k in ["garbage", "waste", "bins"]):
            category = "Waste"
        elif any(k in desc_lower for k in ["music", "band", "amplifiers"]):
            category = "Noise"
        else:
            category = "Heritage Damage"
    elif any(k in desc_lower for k in ["drain", "blockage", "stormwater", "manhole", "sewage", "clogged"]):
        category = "Drain Blockage"
    elif any(k in desc_lower for k in ["flood", "flooded", "flooding", "waterlogging", "rainwater"]):
        category = "Flooding"
    elif any(k in desc_lower for k in ["pothole", "potholes", "crater"]):
        category = "Pothole"
    elif any(k in desc_lower for k in ["streetlight", "streetlights", "lamp post", "unlit", "darkness", "lights out", "substation tripped", "wiring theft"]):
        category = "Streetlight"
    elif any(k in desc_lower for k in ["garbage", "waste", "bins", "dead animal", "dumped"]):
        category = "Waste"
    elif any(k in desc_lower for k in ["music", "drilling", "noise", "amplifiers", "trucks idling"]):
        category = "Noise"
    elif any(k in desc_lower for k in ["44°c", "45°c", "52°c", "heat", "heatwave", "melting", "storing heat", "burns on contact", "full sun"]):
        category = "Heat Hazard"
    elif any(k in desc_lower for k in ["cracked", "sinking", "subsiding", "buckled", "road surface", "footpath", "collapsed", "tarmac", "bridge approach"]):
        category = "Road Damage"
    else:
        category = "Other"
        flag = "NEEDS_REVIEW"

    # Enforce strict category list
    if category not in ALLOWED_CATEGORIES:
        category = "Other"
        flag = "NEEDS_REVIEW"

    # 3. Formulate Reason
    if has_severity:
        reason = f'Urgent priority triggered due to severity term "{triggered_keyword}" in description.'
    else:
        # Cite first 80 characters of description
        short_cite = description if len(description) <= 80 else description[:77] + "..."
        reason = f'Classified as {category} based on description: "{short_cite}".'

    return {
        "complaint_id": complaint_id,
        "category": category,
        "priority": priority,
        "reason": reason,
        "flag": flag
    }


def batch_classify(input_path: str, output_path: str):
    """
    Read input CSV, classify each row, write results CSV.
    Must: flag nulls, not crash on bad rows, produce output even if some rows fail.
    """
    fieldnames = ["complaint_id", "category", "priority", "reason", "flag"]
    results = []

    with open(input_path, mode="r", encoding="utf-8") as infile:
        reader = csv.DictReader(infile)
        for row in reader:
            try:
                classified = classify_complaint(row)
            except Exception as e:
                classified = {
                    "complaint_id": row.get("complaint_id", "UNKNOWN"),
                    "category": "Other",
                    "priority": "Standard",
                    "reason": f"Processing error: {str(e)}",
                    "flag": "NEEDS_REVIEW"
                }
            results.append(classified)

    with open(output_path, mode="w", encoding="utf-8", newline="") as outfile:
        writer = csv.DictWriter(outfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="UC-0A Complaint Classifier")
    parser.add_argument("--input",  required=True, help="Path to test_[city].csv")
    parser.add_argument("--output", required=True, help="Path to write results CSV")
    args = parser.parse_args()
    batch_classify(args.input, args.output)
    print(f"Done. Results written to {args.output}")
