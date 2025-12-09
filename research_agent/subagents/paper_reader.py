"""Paper reader subagent configuration."""

from ..prompts import PAPER_READER_PROMPT
from ..tools import fetch_paper_metadata, fetch_paper_text

PAPER_READER = {
    "name": "paper_reader",
    "description": (
        "Reads a scientific paper and extracts structured facts including "
        "measurements, findings, methods, and claims. Returns facts with exact "
        "quotes and source locations. Use when you have papers that need detailed "
        "fact extraction for building evidence tables."
    ),
    "model": "anthropic:claude-sonnet-4-5",  # Large context, good extraction
    "system_prompt": PAPER_READER_PROMPT,
    "tools": [
        fetch_paper_metadata,
        fetch_paper_text,
    ],
}
