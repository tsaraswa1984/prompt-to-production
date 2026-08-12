# skills.md — UC-X Policy Document Q&A Skills

skills:
  - name: retrieve_documents
    description: Reads and indexes all 3 policy text files (HR, IT, Finance) into structured document section entries.
    input: data_dir (str, directory path containing policy text files)
    output: dict containing indexed sections mapped by document filename and section numbers.
    error_handling: Raises FileNotFoundError if any of the three required policy text files are missing.

  - name: answer_question
    description: Searches the indexed policy documents for the user's query and returns a single-source cited answer or the exact refusal template.
    input: question (str), indexed_docs (dict from retrieve_documents)
    output: str (formatted response with citation or verbatim refusal template)
    error_handling: Returns exact refusal template if question topic is missing or requires cross-document speculation.
