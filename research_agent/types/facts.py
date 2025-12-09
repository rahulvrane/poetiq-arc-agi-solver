"""Type definitions for extracted facts."""

from typing import TypedDict, Optional, Literal, Union
from datetime import datetime


class FactSource(TypedDict):
    """Source information for an extracted fact."""
    paper_doi: Optional[str]
    paper_title: str
    authors: list[str]
    year: Optional[int]
    section: str  # "abstract", "introduction", "methods", "results", "discussion"
    page: Optional[int]


class MeasurementFact(TypedDict):
    """A quantitative measurement from a study."""
    variable: str                    # e.g., "speciation_rate"
    value: float                     # e.g., 0.023
    unit: str                        # e.g., "species/million_years"
    sample_size: Optional[int]       # e.g., 47
    ci_lower: Optional[float]        # Lower confidence bound
    ci_upper: Optional[float]        # Upper confidence bound
    std_error: Optional[float]       # Standard error
    context: str                     # e.g., "island birds in Pacific"


class FindingFact(TypedDict):
    """A relationship or result from a study."""
    relationship: str                # e.g., "island_area -> speciation_rate"
    direction: Literal["positive", "negative", "none", "mixed", "unknown"]
    effect_size: Optional[float]     # e.g., 0.67
    effect_type: Optional[str]       # e.g., "r_squared", "cohens_d", "odds_ratio"
    p_value: Optional[float]         # e.g., 0.003
    sample_size: Optional[int]
    conditions: list[str]            # e.g., ["tropical islands", "passerine birds"]


class MethodFact(TypedDict):
    """A methodological detail from a study."""
    technique: str                   # e.g., "phylogenetic_analysis"
    software: Optional[str]          # e.g., "BEAST v2.6"
    parameters: dict[str, any]       # e.g., {"chain_length": 10000000}
    data_source: Optional[str]       # e.g., "GenBank sequences"


class ClaimFact(TypedDict):
    """A claim or assertion made by authors."""
    claim: str                       # The actual claim text
    claim_type: Literal["conclusion", "interpretation", "speculation", "limitation"]
    supporting_evidence: Optional[str]  # What evidence supports this claim


FactContent = Union[MeasurementFact, FindingFact, MethodFact, ClaimFact]


class ExtractedFact(TypedDict):
    """A single fact extracted from literature."""
    id: str                          # Unique identifier
    source: FactSource               # Where it came from
    fact_type: Literal["measurement", "finding", "method", "claim"]
    content: FactContent             # The actual fact data
    quote: str                       # Exact supporting quote from paper
    confidence: float                # Extraction confidence (0-1)
    extracted_at: str                # ISO timestamp
    extracted_by: str                # Model that extracted this


class FactConflict(TypedDict):
    """A conflict between two facts."""
    fact_id_1: str
    fact_id_2: str
    conflict_type: Literal["value_mismatch", "direction_mismatch", "claim_contradiction"]
    description: str
    resolution: Optional[str]        # How it was resolved, if at all
