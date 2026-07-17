export interface CodeChunk {
  document_id: string;
  jurisdiction?: string | null;
  authority?: string | null;
  code_family?: string | null;
  code_edition?: string | null;
  section?: string | null;
  title?: string | null;
  content: string;
  effective_date?: string | null;
  status: string;
  page?: number | null;
  references: string[];
  applies_to: string[];
}

export interface RetrievedPassage {
  score: number;
  chunk: CodeChunk;
}

export interface Citation {
  authority?: string | null;
  code?: string | null;
  edition?: string | null;
  section?: string | null;
  source_document_id: string;
  page?: number | null;
  effective_date?: string | null;
  retrieved_text_hash: string;
}

export interface CodeAnswerResponse {
  answer: string;
  citations: Citation[];
  passages: RetrievedPassage[];
  assumptions: string[];
  missing_information: string[];
}
