# skills.md — UC-0A Complaint Classifier Skills

skills:
  - name: classify_complaint
    description: Accepts a dictionary representing a single citizen complaint row and classifies it into standardized category, priority, reason, and flag values.
    input: dict containing complaint fields (complaint_id, date_raised, city, ward, location, description, reported_by, days_open)
    output: dict containing keys (complaint_id, category, priority, reason, flag)
    error_handling: If description is null, missing, or ambiguous, defaults category to 'Other', priority to 'Standard', reason citing missing description, and flag to 'NEEDS_REVIEW'.

  - name: batch_classify
    description: Reads an input CSV of citizen complaints, processes each row via classify_complaint, and writes the output records to a target CSV file.
    input: input_path (str, path to input CSV), output_path (str, path to write output CSV)
    output: Writes output CSV file containing headers complaint_id, category, priority, reason, flag
    error_handling: Handles missing rows, corrupt entries, or file errors gracefully without failing the entire batch process.
