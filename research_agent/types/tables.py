"""Type definitions for data tables."""

from typing import TypedDict, Optional, Literal, Any


class ColumnDef(TypedDict):
    """Definition of a table column."""
    name: str                        # Column name (identifier)
    dtype: Literal["numeric", "categorical", "text", "boolean", "datetime"]
    unit: Optional[str]              # e.g., "km^2", "species/Myr"
    description: str                 # Human-readable description
    nullable: bool                   # Whether null values are allowed


class DataConflict(TypedDict):
    """A conflict encountered during data compilation."""
    cell: str                        # "row_id:column_name"
    values: list[Any]                # Conflicting values
    sources: list[str]               # Fact IDs that provided each value
    resolved_to: Any                 # Final value chosen
    resolution_reason: str           # Why this value was chosen


class TableProvenance(TypedDict):
    """Provenance tracking for a data table."""
    cell_sources: dict[str, list[str]]  # "row_id:col_name" -> [fact_ids]
    conflicts: list[DataConflict]        # Conflicts encountered
    missing_reasons: dict[str, str]      # "row_id:col_name" -> why missing


class DataTable(TypedDict):
    """A compiled dataset ready for analysis."""
    id: str                          # Unique identifier
    name: str                        # Human-readable name
    description: str                 # What this table contains
    columns: list[ColumnDef]         # Column definitions
    rows: list[dict[str, Any]]       # Actual data rows
    n_rows: int                      # Number of rows
    n_columns: int                   # Number of columns
    provenance: TableProvenance      # Where each cell came from
    created_at: str                  # ISO timestamp
    row_unit: str                    # What each row represents (e.g., "study", "species")
    quality_notes: list[str]         # Any quality issues noted
