"""Critic subagent configuration."""

from ..prompts import CRITIC_PROMPT
from ..tools import semantic_scholar_search

CRITIC = {
    "name": "critic",
    "description": (
        "Critically evaluates hypotheses for weaknesses, contradictions, and gaps. "
        "Searches for contradicting evidence and suggests refinements. Use after "
        "generating a hypothesis to stress-test it before accepting. Provides "
        "structured critique with severity ratings."
    ),
    "model": "openai:gpt-4o",  # Different provider for diversity of perspective
    "system_prompt": CRITIC_PROMPT,
    "tools": [
        semantic_scholar_search,  # Can search for contradicting literature
    ],
}
