# skills.md — UC-0C Ward Budget Calculator Skills

skills:
  - name: load_dataset
    description: Reads the ward budget CSV file, validates required schema headers, flags null actual_spend rows, and extracts filtered rows for a target ward and category.
    input: input_path (str), target_ward (str), target_category (str)
    output: tuple of (filtered_rows: list of dict, null_flagged_rows: list of dict)
    error_handling: Raises ValueError if dataset file is corrupted or required columns (period, ward, category, budgeted_amount, actual_spend) are missing.

  - name: compute_growth
    description: Takes filtered rows for a single ward/category and computes period-over-period growth (% change), outputting structured records with explicit formula strings and status notes.
    input: filtered_rows (list of dict), growth_type (str, e.g., 'MoM')
    output: list of dict containing (period, ward, category, budgeted_amount, actual_spend, mom_growth_pct, formula_used, status_notes)
    error_handling: Handles missing prior-period baseline or null actual_spend by setting mom_growth_pct to 'NULL' and adding explanatory status notes.
