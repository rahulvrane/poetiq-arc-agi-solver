"""Statistician subagent configuration."""

from ..prompts import STATISTICIAN_PROMPT
from ..tools import python_sandbox

STATISTICIAN = {
    "name": "statistician",
    "description": (
        "Performs statistical analyses on data tables including correlations, "
        "regressions, t-tests, ANOVA, and more. Generates Python code, executes "
        "in sandbox, and interprets results with effect sizes and confidence "
        "intervals. Use when you need to test statistical relationships in data."
    ),
    "model": "openai:gpt-4o",  # Strong at code generation
    "system_prompt": STATISTICIAN_PROMPT,
    "tools": [
        python_sandbox,
    ],
}
