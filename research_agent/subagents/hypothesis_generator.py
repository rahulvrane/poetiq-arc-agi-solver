"""Hypothesis generator subagent configuration."""

from ..prompts import HYPOTHESIS_GENERATOR_PROMPT

HYPOTHESIS_GENERATOR = {
    "name": "hypothesis_generator",
    "description": (
        "Generates novel, testable research hypotheses based on literature, "
        "extracted facts, and statistical analyses. Produces structured hypotheses "
        "with mechanisms and specific predictions. Use when you have accumulated "
        "enough evidence and need to formulate or refine hypotheses."
    ),
    "model": "anthropic:claude-sonnet-4-5",  # Creative reasoning
    "system_prompt": HYPOTHESIS_GENERATOR_PROMPT,
    "tools": [],  # Uses filesystem tools only
}
