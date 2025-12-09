"""Subagent configurations for the research agent system."""

from .literature_scout import LITERATURE_SCOUT
from .paper_reader import PAPER_READER
from .fact_compiler import FACT_COMPILER
from .statistician import STATISTICIAN
from .modeler import MODELER
from .hypothesis_generator import HYPOTHESIS_GENERATOR
from .critic import CRITIC
from .synthesizer import SYNTHESIZER

# All subagents in recommended order
ALL_SUBAGENTS = [
    LITERATURE_SCOUT,
    PAPER_READER,
    FACT_COMPILER,
    STATISTICIAN,
    MODELER,
    HYPOTHESIS_GENERATOR,
    CRITIC,
    SYNTHESIZER,
]

__all__ = [
    "LITERATURE_SCOUT",
    "PAPER_READER",
    "FACT_COMPILER",
    "STATISTICIAN",
    "MODELER",
    "HYPOTHESIS_GENERATOR",
    "CRITIC",
    "SYNTHESIZER",
    "ALL_SUBAGENTS",
]
