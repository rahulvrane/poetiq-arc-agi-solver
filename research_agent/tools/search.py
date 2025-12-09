"""Literature search tools using academic APIs."""

import os
import asyncio
from typing import Optional
import httpx

from ..types import Paper, SearchResult
from .utils import generate_id, now_iso


# Rate limiting for APIs
_rate_limiters: dict[str, asyncio.Semaphore] = {}


def _get_limiter(api: str, max_concurrent: int = 5) -> asyncio.Semaphore:
    """Get or create a rate limiter for an API."""
    if api not in _rate_limiters:
        _rate_limiters[api] = asyncio.Semaphore(max_concurrent)
    return _rate_limiters[api]


async def semantic_scholar_search(
    query: str,
    max_results: int = 20,
    year_min: Optional[int] = None,
    year_max: Optional[int] = None,
    fields_of_study: Optional[list[str]] = None,
    open_access_only: bool = False,
) -> SearchResult:
    """
    Search Semantic Scholar for academic papers.

    Args:
        query: Search query string
        max_results: Maximum number of results (default 20, max 100)
        year_min: Minimum publication year
        year_max: Maximum publication year
        fields_of_study: Filter by fields (e.g., ["Biology", "Medicine"])
        open_access_only: Only return open access papers

    Returns:
        SearchResult with papers list and metadata
    """
    base_url = "https://api.semanticscholar.org/graph/v1/paper/search"

    params = {
        "query": query,
        "limit": min(max_results, 100),
        "fields": "paperId,title,abstract,year,authors,citationCount,venue,externalIds,isOpenAccess,openAccessPdf",
    }

    if year_min or year_max:
        year_filter = f"{year_min or ''}-{year_max or ''}"
        params["year"] = year_filter

    if fields_of_study:
        params["fieldsOfStudy"] = ",".join(fields_of_study)

    if open_access_only:
        params["openAccessPdf"] = ""

    async with _get_limiter("semantic_scholar"):
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                response = await client.get(base_url, params=params)
                response.raise_for_status()
                data = response.json()
            except httpx.HTTPError as e:
                return SearchResult(
                    id=generate_id(),
                    query=query,
                    source="semantic_scholar",
                    total_results=0,
                    papers_returned=0,
                    papers=[],
                    executed_at=now_iso(),
                )

    papers = []
    for paper in data.get("data", []):
        external_ids = paper.get("externalIds", {})
        open_access_pdf = paper.get("openAccessPdf", {})

        papers.append(Paper(
            id=generate_id(),
            doi=external_ids.get("DOI"),
            title=paper.get("title", ""),
            abstract=paper.get("abstract"),
            authors=[
                {"name": a.get("name", ""), "author_id": a.get("authorId"), "affiliations": []}
                for a in paper.get("authors", [])
            ],
            year=paper.get("year"),
            venue=paper.get("venue"),
            citation_count=paper.get("citationCount"),
            semantic_scholar_id=paper.get("paperId"),
            pubmed_id=external_ids.get("PubMed"),
            arxiv_id=external_ids.get("ArXiv"),
            pdf_url=open_access_pdf.get("url") if open_access_pdf else None,
            is_open_access=paper.get("isOpenAccess", False),
            status="indexed",
            facts_count=0,
            relevance_score=None,
            relevance_notes=None,
            added_at=now_iso(),
            source="semantic_scholar",
        ))

    return SearchResult(
        id=generate_id(),
        query=query,
        source="semantic_scholar",
        total_results=data.get("total", len(papers)),
        papers_returned=len(papers),
        papers=papers,
        executed_at=now_iso(),
    )


async def pubmed_search(
    query: str,
    max_results: int = 20,
    year_min: Optional[int] = None,
    year_max: Optional[int] = None,
) -> SearchResult:
    """
    Search PubMed for biomedical literature.

    Args:
        query: Search query string
        max_results: Maximum results to return
        year_min: Minimum publication year
        year_max: Maximum publication year

    Returns:
        SearchResult with papers list
    """
    search_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
    summary_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"

    # Build date filter
    date_filter = ""
    if year_min or year_max:
        min_year = year_min or 1900
        max_year = year_max or 2100
        date_filter = f" AND {min_year}:{max_year}[dp]"

    async with _get_limiter("pubmed", max_concurrent=3):
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                # Search for IDs
                search_params = {
                    "db": "pubmed",
                    "term": query + date_filter,
                    "retmax": max_results,
                    "retmode": "json",
                }
                search_response = await client.get(search_url, params=search_params)
                search_response.raise_for_status()
                search_data = search_response.json()

                ids = search_data.get("esearchresult", {}).get("idlist", [])

                if not ids:
                    return SearchResult(
                        id=generate_id(),
                        query=query,
                        source="pubmed",
                        total_results=0,
                        papers_returned=0,
                        papers=[],
                        executed_at=now_iso(),
                    )

                # Get summaries
                summary_params = {
                    "db": "pubmed",
                    "id": ",".join(ids),
                    "retmode": "json",
                }
                summary_response = await client.get(summary_url, params=summary_params)
                summary_response.raise_for_status()
                summary_data = summary_response.json()

            except httpx.HTTPError as e:
                return SearchResult(
                    id=generate_id(),
                    query=query,
                    source="pubmed",
                    total_results=0,
                    papers_returned=0,
                    papers=[],
                    executed_at=now_iso(),
                )

    papers = []
    result = summary_data.get("result", {})

    for pmid in ids:
        if pmid not in result:
            continue

        paper_data = result[pmid]
        authors = paper_data.get("authors", [])

        papers.append(Paper(
            id=generate_id(),
            doi=paper_data.get("elocationid", "").replace("doi: ", "") or None,
            title=paper_data.get("title", ""),
            abstract=None,  # PubMed summary doesn't include abstract
            authors=[
                {"name": a.get("name", ""), "author_id": None, "affiliations": []}
                for a in authors
            ],
            year=int(paper_data.get("pubdate", "")[:4]) if paper_data.get("pubdate") else None,
            venue=paper_data.get("source"),
            citation_count=None,
            semantic_scholar_id=None,
            pubmed_id=pmid,
            arxiv_id=None,
            pdf_url=None,
            is_open_access=False,
            status="indexed",
            facts_count=0,
            relevance_score=None,
            relevance_notes=None,
            added_at=now_iso(),
            source="pubmed",
        ))

    total = int(search_data.get("esearchresult", {}).get("count", len(papers)))

    return SearchResult(
        id=generate_id(),
        query=query,
        source="pubmed",
        total_results=total,
        papers_returned=len(papers),
        papers=papers,
        executed_at=now_iso(),
    )


async def arxiv_search(
    query: str,
    max_results: int = 20,
    category: Optional[str] = None,
    sort_by: str = "relevance",
) -> SearchResult:
    """
    Search arXiv for preprints.

    Args:
        query: Search query
        max_results: Maximum results
        category: arXiv category (e.g., "q-bio.PE" for evolutionary biology)
        sort_by: Sort order ("relevance", "lastUpdatedDate", "submittedDate")

    Returns:
        SearchResult with papers list
    """
    import xml.etree.ElementTree as ET

    base_url = "http://export.arxiv.org/api/query"

    search_query = f"all:{query}"
    if category:
        search_query = f"cat:{category} AND {search_query}"

    params = {
        "search_query": search_query,
        "max_results": max_results,
        "sortBy": sort_by,
        "sortOrder": "descending",
    }

    async with _get_limiter("arxiv", max_concurrent=3):
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                response = await client.get(base_url, params=params)
                response.raise_for_status()
                xml_content = response.text
            except httpx.HTTPError as e:
                return SearchResult(
                    id=generate_id(),
                    query=query,
                    source="arxiv",
                    total_results=0,
                    papers_returned=0,
                    papers=[],
                    executed_at=now_iso(),
                )

    # Parse XML
    root = ET.fromstring(xml_content)
    ns = {"atom": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}

    papers = []
    for entry in root.findall("atom:entry", ns):
        # Extract arXiv ID from the id URL
        arxiv_url = entry.find("atom:id", ns)
        arxiv_id = arxiv_url.text.split("/abs/")[-1] if arxiv_url is not None else None

        title_elem = entry.find("atom:title", ns)
        abstract_elem = entry.find("atom:summary", ns)
        published_elem = entry.find("atom:published", ns)

        authors = []
        for author in entry.findall("atom:author", ns):
            name_elem = author.find("atom:name", ns)
            if name_elem is not None:
                authors.append({
                    "name": name_elem.text,
                    "author_id": None,
                    "affiliations": [],
                })

        # Get categories
        categories = []
        for cat in entry.findall("atom:category", ns):
            term = cat.get("term")
            if term:
                categories.append(term)

        # Get PDF link
        pdf_url = None
        for link in entry.findall("atom:link", ns):
            if link.get("title") == "pdf":
                pdf_url = link.get("href")
                break

        year = None
        if published_elem is not None and published_elem.text:
            year = int(published_elem.text[:4])

        papers.append(Paper(
            id=generate_id(),
            doi=None,
            title=title_elem.text.strip() if title_elem is not None else "",
            abstract=abstract_elem.text.strip() if abstract_elem is not None else None,
            authors=authors,
            year=year,
            venue="arXiv",
            citation_count=None,
            semantic_scholar_id=None,
            pubmed_id=None,
            arxiv_id=arxiv_id,
            pdf_url=pdf_url,
            is_open_access=True,
            status="indexed",
            facts_count=0,
            relevance_score=None,
            relevance_notes=None,
            added_at=now_iso(),
            source="arxiv",
        ))

    # Get total results from opensearch:totalResults
    total_elem = root.find("{http://a9.com/-/spec/opensearch/1.1/}totalResults")
    total = int(total_elem.text) if total_elem is not None else len(papers)

    return SearchResult(
        id=generate_id(),
        query=query,
        source="arxiv",
        total_results=total,
        papers_returned=len(papers),
        papers=papers,
        executed_at=now_iso(),
    )
