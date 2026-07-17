from pydantic import BaseModel, Field


class CodeChunk(BaseModel):
    """A chunk of code text, divided by legal/code hierarchy (spec section 10)."""

    document_id: str
    jurisdiction: str | None = None
    authority: str | None = None
    code_family: str | None = None  # e.g. "IBC"
    code_edition: str | None = None  # e.g. "2021"
    section: str | None = None  # e.g. "1006.2.1"
    title: str | None = None
    content: str
    effective_date: str | None = None
    status: str = "active"  # active | superseded
    source_url: str | None = None
    page: int | None = None
    parent_section: str | None = None
    references: list[str] = Field(default_factory=list)
    applies_to: list[str] = Field(default_factory=list)


class Citation(BaseModel):
    authority: str | None = None
    code: str | None = None
    edition: str | None = None
    section: str | None = None
    source_document_id: str
    page: int | None = None
    effective_date: str | None = None
    retrieved_text_hash: str


class RetrievedPassage(BaseModel):
    score: float
    chunk: CodeChunk


class CodeSearchRequest(BaseModel):
    query: str
    jurisdiction: str | None = None
    code_family: str | None = None
    top_k: int | None = None


class CodeSearchResponse(BaseModel):
    query: str
    passages: list[RetrievedPassage]


class CodeAnswerRequest(BaseModel):
    query: str
    jurisdiction: str | None = None
    code_family: str | None = None
    top_k: int | None = None


class CodeAnswerResponse(BaseModel):
    answer: str
    citations: list[Citation]
    passages: list[RetrievedPassage]
    assumptions: list[str] = Field(default_factory=list)
    missing_information: list[str] = Field(default_factory=list)
