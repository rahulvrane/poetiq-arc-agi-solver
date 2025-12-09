"""Literature scout subagent configuration."""

from ..prompts import LITERATURE_SCOUT_PROMPT
from ..tools import semantic_scholar_search, pubmed_search, arxiv_search

LITERATURE_SCOUT = {
    "name": "literature_scout",
    "description": (
        "Searches academic databases (Semantic Scholar, PubMed, arXiv) to find "
        "relevant papers for a research question. Returns prioritized list of "
        "paper metadata with relevance assessments. Use when you need to discover "
        "literature on a topic, expand the paper collection, or search for "
        "specific subtopics."
    ),
    "model": "anthropic:claude-haiku-4-5",  # Fast, cost-effective for search
    "system_prompt": LITERATURE_SCOUT_PROMPT,
    "tools": [
        semantic_scholar_search,
        pubmed_search,
        arxiv_search,
    ],
}
