"""Synthesizer subagent configuration."""

from ..prompts import SYNTHESIZER_PROMPT

SYNTHESIZER = {
    "name": "synthesizer",
    "description": (
        "Writes polished research reports synthesizing all findings. Produces "
        "well-structured documents with proper citations and clear arguments. "
        "Use when ready to produce the final research output with conclusions "
        "and suggested next steps."
    ),
    "model": "anthropic:claude-sonnet-4-5",  # Best writing quality
    "system_prompt": SYNTHESIZER_PROMPT,
    "tools": [],  # Uses filesystem tools only
}
