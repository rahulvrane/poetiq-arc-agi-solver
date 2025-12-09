"""Modeler subagent configuration."""

from ..prompts import MODELER_PROMPT
from ..tools import python_sandbox

MODELER = {
    "name": "modeler",
    "description": (
        "Fits statistical and machine learning models to data tables. Handles "
        "model selection, fitting, diagnostics, and validation. Use when you need "
        "to build predictive models or test complex multi-variable relationships "
        "with proper model validation."
    ),
    "model": "openai:gpt-4o",  # Strong at ML code
    "system_prompt": MODELER_PROMPT,
    "tools": [
        python_sandbox,
    ],
}
