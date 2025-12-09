"""Fact compiler subagent configuration."""

from ..prompts import FACT_COMPILER_PROMPT

FACT_COMPILER = {
    "name": "fact_compiler",
    "description": (
        "Aggregates extracted facts from multiple papers into structured data "
        "tables ready for statistical analysis. Handles deduplication, conflict "
        "resolution, and provenance tracking. Use when you have facts from multiple "
        "papers and need to build a dataset for analysis."
    ),
    "model": "anthropic:claude-sonnet-4-5",  # Good at structured reasoning
    "system_prompt": FACT_COMPILER_PROMPT,
    "tools": [],  # Uses filesystem tools only (included by default)
}
