"""Type definitions for statistical analyses."""

from typing import TypedDict, Optional, Literal, Any


class AssumptionCheck(TypedDict):
    """Result of checking a statistical assumption."""
    assumption: str                  # e.g., "normality", "homoscedasticity"
    test_used: str                   # e.g., "shapiro_wilk", "levene"
    test_statistic: Optional[float]
    p_value: Optional[float]
    passed: bool                     # Whether assumption is met
    notes: Optional[str]             # Additional notes


class AnalysisResult(TypedDict):
    """Result of a statistical analysis."""
    id: str                          # Unique identifier
    analysis_type: str               # e.g., "correlation", "regression", "t_test"
    table_id: str                    # Which table was analyzed
    specification: str               # What was requested (natural language)

    # Core results
    test_name: str                   # Specific test used
    test_statistic: Optional[float]  # e.g., t, F, chi-square
    p_value: Optional[float]
    effect_size: Optional[float]
    effect_size_type: Optional[str]  # e.g., "r", "d", "eta_squared"
    effect_interpretation: Optional[Literal["negligible", "small", "medium", "large"]]
    confidence_interval: Optional[tuple[float, float]]

    # For regression models
    coefficients: Optional[dict[str, dict[str, float]]]  # var -> {estimate, se, t, p}
    r_squared: Optional[float]
    adj_r_squared: Optional[float]

    # Sample info
    sample_size: int
    degrees_of_freedom: Optional[int]

    # Assumptions and diagnostics
    assumptions_checked: list[AssumptionCheck]

    # Interpretation
    interpretation: str              # Plain English interpretation
    caveats: list[str]               # Limitations and warnings

    # Reproducibility
    code_executed: str               # The actual Python code run
    raw_output: str                  # Full output from execution

    # Metadata
    created_at: str                  # ISO timestamp
