# skills.md — UC-0B Policy Summarizer Skills

skills:
  - name: retrieve_policy
    description: Reads a plain text policy document from disk and parses it into structured sections and numbered clauses.
    input: input_path (str, path to text file)
    output: dict containing document title, reference metadata, and a list of section objects with numbered clauses.
    error_handling: Raises FileNotFoundError if file is missing; raises ValueError if document contains no recognizable numbered clauses.

  - name: summarize_policy
    description: Takes structured policy sections and generates a comprehensive summary ensuring every numbered clause is preserved with all binding verbs and dual conditions intact.
    input: policy_data (dict from retrieve_policy)
    output: str (formatted text summary ready for file output)
    error_handling: Flags complex clauses or missing sub-clauses explicitly with 'VERBATIM_QUOTE_FLAG'.
