"""Configuration for the research agent system."""

from typing import TypedDict, Optional, Literal
from dataclasses import dataclass, field


@dataclass
class ResearchConfig:
    """Configuration for a research session."""

    # Research parameters
    max_papers: int = 50
    max_iterations: int = 20
    confidence_threshold: float = 0.7

    # Model settings
    orchestrator_model: str = "anthropic:claude-sonnet-4-5"
    temperature: float = 0.7

    # Execution settings
    sandbox_timeout: float = 60.0
    request_timeout: float = 120.0

    # Human-in-the-loop settings
    require_approval_for_final_report: bool = True
    require_approval_for_hypotheses: bool = False

    # Storage settings
    persistence_enabled: bool = True
    workbench_path: str = "/workbench"

    # Logging
    verbose: bool = True
    log_level: str = "INFO"


# Default configuration
DEFAULT_CONFIG = ResearchConfig()


# Preset configurations for different use cases
PRESETS = {
    "quick": ResearchConfig(
        max_papers=20,
        max_iterations=10,
        confidence_threshold=0.6,
    ),
    "thorough": ResearchConfig(
        max_papers=100,
        max_iterations=30,
        confidence_threshold=0.8,
    ),
    "exploratory": ResearchConfig(
        max_papers=30,
        max_iterations=15,
        confidence_threshold=0.5,
        temperature=0.9,
    ),
}


def get_config(preset: Optional[str] = None, **overrides) -> ResearchConfig:
    """Get configuration with optional preset and overrides."""
    if preset and preset in PRESETS:
        config = PRESETS[preset]
    else:
        config = DEFAULT_CONFIG

    # Apply overrides
    if overrides:
        config_dict = {
            k: v for k, v in config.__dict__.items()
        }
        config_dict.update(overrides)
        config = ResearchConfig(**config_dict)

    return config
