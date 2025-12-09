"""Tools for fetching paper content."""

import asyncio
from typing import Optional
import httpx

from ..types import Paper
from .utils import generate_id, now_iso


async def fetch_paper_metadata(
    identifier: str,
    identifier_type: str = "doi",
) -> Optional[Paper]:
    """
    Fetch detailed metadata for a paper.

    Args:
        identifier: Paper identifier (DOI, arXiv ID, or Semantic Scholar ID)
        identifier_type: Type of identifier ("doi", "arxiv", "s2")

    Returns:
        Paper with full metadata, or None if not found
    """
    if identifier_type == "doi":
        url = f"https://api.semanticscholar.org/graph/v1/paper/DOI:{identifier}"
    elif identifier_type == "arxiv":
        url = f"https://api.semanticscholar.org/graph/v1/paper/arXiv:{identifier}"
    elif identifier_type == "s2":
        url = f"https://api.semanticscholar.org/graph/v1/paper/{identifier}"
    else:
        return None

    params = {
        "fields": "paperId,title,abstract,year,authors,citationCount,venue,externalIds,isOpenAccess,openAccessPdf,references,citations"
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.get(url, params=params)
            if response.status_code == 404:
                return None
            response.raise_for_status()
            data = response.json()
        except httpx.HTTPError:
            return None

    external_ids = data.get("externalIds", {})
    open_access_pdf = data.get("openAccessPdf", {})

    return Paper(
        id=generate_id(),
        doi=external_ids.get("DOI"),
        title=data.get("title", ""),
        abstract=data.get("abstract"),
        authors=[
            {
                "name": a.get("name", ""),
                "author_id": a.get("authorId"),
                "affiliations": [],
            }
            for a in data.get("authors", [])
        ],
        year=data.get("year"),
        venue=data.get("venue"),
        citation_count=data.get("citationCount"),
        semantic_scholar_id=data.get("paperId"),
        pubmed_id=external_ids.get("PubMed"),
        arxiv_id=external_ids.get("ArXiv"),
        pdf_url=open_access_pdf.get("url") if open_access_pdf else None,
        is_open_access=data.get("isOpenAccess", False),
        status="indexed",
        facts_count=0,
        relevance_score=None,
        relevance_notes=None,
        added_at=now_iso(),
        source="semantic_scholar",
    )


async def fetch_paper_text(
    paper: Paper,
    sections: Optional[list[str]] = None,
) -> dict:
    """
    Fetch the full text of a paper if available.

    Args:
        paper: Paper object with metadata
        sections: Optional list of sections to extract (e.g., ["abstract", "methods"])

    Returns:
        Dict with paper text sections
    """
    result = {
        "paper_id": paper["id"],
        "doi": paper.get("doi"),
        "title": paper.get("title"),
        "sections": {},
        "full_text_available": False,
    }

    # Always include abstract if available
    if paper.get("abstract"):
        result["sections"]["abstract"] = paper["abstract"]

    # Try to get TLDR from Semantic Scholar
    if paper.get("semantic_scholar_id"):
        url = f"https://api.semanticscholar.org/graph/v1/paper/{paper['semantic_scholar_id']}"
        params = {"fields": "tldr"}

        async with httpx.AsyncClient(timeout=15.0) as client:
            try:
                response = await client.get(url, params=params)
                if response.status_code == 200:
                    data = response.json()
                    tldr = data.get("tldr", {})
                    if tldr and tldr.get("text"):
                        result["sections"]["tldr"] = tldr["text"]
            except httpx.HTTPError:
                pass

    # If PDF URL is available, note it for potential future extraction
    if paper.get("pdf_url"):
        result["pdf_url"] = paper["pdf_url"]
        result["full_text_available"] = True

    return result


async def fetch_paper_batch(
    identifiers: list[tuple[str, str]],
    concurrency: int = 5,
) -> list[Optional[Paper]]:
    """
    Fetch metadata for multiple papers concurrently.

    Args:
        identifiers: List of (identifier, identifier_type) tuples
        concurrency: Maximum concurrent requests

    Returns:
        List of Paper objects (or None for failed fetches)
    """
    semaphore = asyncio.Semaphore(concurrency)

    async def fetch_one(identifier: str, id_type: str) -> Optional[Paper]:
        async with semaphore:
            return await fetch_paper_metadata(identifier, id_type)

    tasks = [fetch_one(ident, id_type) for ident, id_type in identifiers]
    return await asyncio.gather(*tasks)
