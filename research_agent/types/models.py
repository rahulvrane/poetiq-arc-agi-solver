"""Type definitions for fitted models."""

from typing import TypedDict, Optional, Literal


class ModelCoefficient(TypedDict):
    """A coefficient from a fitted model."""
    variable: str
    estimate: float
    std_error: float
    t_statistic: Optional[float]
    z_statistic: Optional[float]
    p_value: float
    ci_lower: float
    ci_upper: float


class FittedModel(TypedDict):
    """A fitted statistical/ML model."""
    id: str                          # Unique identifier
    model_type: str                  # e.g., "linear_regression", "logistic", "random_forest"
    table_id: str                    # Source data table
    specification: str               # Model specification string
    formula: Optional[str]           # R-style formula if applicable

    # Variables
    target_variable: str
    predictor_variables: list[str]

    # Fit statistics
    r_squared: Optional[float]
    adj_r_squared: Optional[float]
    aic: Optional[float]
    bic: Optional[float]
    log_likelihood: Optional[float]
    rmse: Optional[float]
    mae: Optional[float]

    # Coefficients (for interpretable models)
    coefficients: Optional[dict[str, ModelCoefficient]]

    # Cross-validation results
    cv_scores: Optional[list[float]]
    cv_mean: Optional[float]
    cv_std: Optional[float]

    # Diagnostics
    diagnostics: dict[str, dict]     # Various diagnostic tests

    # Serialized model for predictions
    serialized_model: Optional[str]  # Base64-encoded pickle

    # Interpretation
    interpretation: str
    assumptions_notes: list[str]
    limitations: list[str]

    # Metadata
    created_at: str
    code_executed: str
