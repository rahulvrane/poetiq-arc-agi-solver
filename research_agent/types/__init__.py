"""Type definitions for the research agent system."""

from .facts import (
    FactSource,
    MeasurementFact,
    FindingFact,
    MethodFact,
    ClaimFact,
    ExtractedFact,
    FactConflict,
)
from .tables import (
    ColumnDef,
    DataConflict,
    TableProvenance,
    DataTable,
)
from .analyses import (
    AssumptionCheck,
    AnalysisResult,
)
from .models import (
    ModelCoefficient,
    FittedModel,
)
from .hypotheses import (
    Prediction,
    Hypothesis,
    Critique,
    CritiqueWeakness,
)
from .papers import (
    Author,
    Paper,
    SearchResult,
)

__all__ = [
    # Facts
    "FactSource",
    "MeasurementFact",
    "FindingFact",
    "MethodFact",
    "ClaimFact",
    "ExtractedFact",
    "FactConflict",
    # Tables
    "ColumnDef",
    "DataConflict",
    "TableProvenance",
    "DataTable",
    # Analyses
    "AssumptionCheck",
    "AnalysisResult",
    # Models
    "ModelCoefficient",
    "FittedModel",
    # Hypotheses
    "Prediction",
    "Hypothesis",
    "Critique",
    "CritiqueWeakness",
    # Papers
    "Author",
    "Paper",
    "SearchResult",
]
