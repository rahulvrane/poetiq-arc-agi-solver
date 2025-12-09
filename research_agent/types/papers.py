"""Type definitions for papers and search results."""

from typing import TypedDict, Optional, Literal


class Author(TypedDict):
    """An author of a paper."""
    name: str
    author_id: Optional[str]         # Semantic Scholar ID or ORCID
    affiliations: list[str]


class Paper(TypedDict):
    """A paper in the library."""
    id: str                          # Internal ID
    doi: Optional[str]
    title: str
    abstract: Optional[str]
    authors: list[Author]
    year: Optional[int]
    venue: Optional[str]             # Journal or conference
    citation_count: Optional[int]

    # External IDs
    semantic_scholar_id: Optional[str]
    pubmed_id: Optional[str]
    arxiv_id: Optional[str]

    # Availability
    pdf_url: Optional[str]
    is_open_access: bool

    # Processing status
    status: Literal["indexed", "facts_extracted", "failed"]
    facts_count: int                 # Number of facts extracted

    # Relevance
    relevance_score: Optional[float] # 0-1, relevance to research question
    relevance_notes: Optional[str]

    # Metadata
    added_at: str                    # ISO timestamp
    source: str                      # Where we found this paper


class SearchResult(TypedDict):
    """Result of a literature search."""
    id: str
    query: str
    source: Literal["semantic_scholar", "pubmed", "arxiv", "crossref"]
    total_results: int
    papers_returned: int
    papers: list[Paper]
    executed_at: str
