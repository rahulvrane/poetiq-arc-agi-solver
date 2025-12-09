"""Type definitions for hypotheses and critiques."""

from typing import TypedDict, Optional, Literal


class Prediction(TypedDict):
    """A testable prediction from a hypothesis."""
    id: str
    description: str                 # What is predicted
    test: str                        # How to test it
    expected_result: str             # What we expect to see
    variables_involved: list[str]    # Variables in the prediction
    tested: bool                     # Whether this has been tested
    test_result: Optional[str]       # Result if tested
    supported: Optional[bool]        # Whether prediction was supported


class EvidenceLink(TypedDict):
    """A link to supporting or contradicting evidence."""
    evidence_type: Literal["fact", "analysis", "model", "literature"]
    evidence_id: str
    summary: str
    strength: Literal["strong", "moderate", "weak"]


class Hypothesis(TypedDict):
    """A research hypothesis with evidence."""
    id: str
    statement: str                   # The hypothesis statement
    mechanism: str                   # Proposed causal pathway/explanation

    # Evidence
    supporting_evidence: list[EvidenceLink]
    contradicting_evidence: list[EvidenceLink]

    # Predictions
    predictions: list[Prediction]

    # Assumptions
    assumptions: list[str]

    # Scores
    evidence_score: float            # 0-1, based on evidence
    novelty_score: float             # 0-1, how novel is this
    testability_score: float         # 0-1, how testable

    # Status
    status: Literal["proposed", "supported", "refuted", "inconclusive", "refined"]
    refinement_of: Optional[str]     # ID of hypothesis this refines
    refined_by: Optional[str]        # ID of hypothesis that refined this

    # Metadata
    created_at: str
    iteration: int                   # Which iteration produced this


class CritiqueWeakness(TypedDict):
    """A weakness identified in a hypothesis."""
    dimension: Literal[
        "logical_coherence",
        "evidence_support",
        "alternative_explanations",
        "contradictions",
        "testability",
        "assumptions",
        "generalizability"
    ]
    issue: str
    severity: Literal["minor", "moderate", "major", "critical"]
    evidence: Optional[str]          # Supporting evidence for this critique
    suggestion: Optional[str]        # How to address this


class Critique(TypedDict):
    """A critique of a hypothesis."""
    id: str
    hypothesis_id: str

    # Assessment
    overall_assessment: Literal[
        "strong",
        "promising",
        "needs_refinement",
        "weak",
        "should_reject"
    ]
    confidence_adjustment: float     # How much to adjust confidence (-1 to +1)

    # Details
    strengths: list[str]
    weaknesses: list[CritiqueWeakness]
    contradicting_evidence: list[EvidenceLink]

    # Suggestions
    refinement_suggestions: list[str]
    additional_tests_needed: list[str]

    # Metadata
    created_at: str
    critic_model: str                # Which model produced this critique
