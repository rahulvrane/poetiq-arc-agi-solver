"""
Research Agent - A Deep Agents-based system for systematic research.

This package implements a multi-agent research system capable of:
- Literature discovery and review
- Fact extraction from papers
- Data compilation and tabulation
- Statistical analysis
- Model fitting
- Hypothesis generation and refinement
- Report synthesis
"""

from .main import create_research_agent, run_research
from .config import ResearchConfig

__version__ = "0.1.0"
__all__ = ["create_research_agent", "run_research", "ResearchConfig"]
