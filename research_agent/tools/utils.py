"""Utility functions for the research agent."""

import uuid
from datetime import datetime, timezone


def generate_id(prefix: str = "") -> str:
    """Generate a unique identifier."""
    uid = uuid.uuid4().hex[:12]
    if prefix:
        return f"{prefix}_{uid}"
    return uid


def now_iso() -> str:
    """Get current timestamp in ISO format."""
    return datetime.now(timezone.utc).isoformat()


def truncate_text(text: str, max_length: int = 500, suffix: str = "...") -> str:
    """Truncate text to max length with suffix."""
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def safe_json_loads(text: str, default: any = None) -> any:
    """Safely parse JSON with a default value."""
    import json
    try:
        return json.loads(text)
    except (json.JSONDecodeError, TypeError):
        return default


def chunk_list(lst: list, chunk_size: int) -> list[list]:
    """Split a list into chunks of specified size."""
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]


def deduplicate_by_key(items: list[dict], key: str) -> list[dict]:
    """Deduplicate a list of dicts by a key, keeping first occurrence."""
    seen = set()
    result = []
    for item in items:
        k = item.get(key)
        if k is not None and k not in seen:
            seen.add(k)
            result.append(item)
        elif k is None:
            result.append(item)
    return result


def merge_dicts(*dicts: dict) -> dict:
    """Merge multiple dicts, later values override earlier ones."""
    result = {}
    for d in dicts:
        result.update(d)
    return result


def extract_json_from_text(text: str) -> str | None:
    """Extract JSON from text that may contain other content."""
    import json
    import re

    # Try to find JSON block in markdown
    json_match = re.search(r'```json\s*(.*?)\s*```', text, re.DOTALL)
    if json_match:
        try:
            json.loads(json_match.group(1))
            return json_match.group(1)
        except json.JSONDecodeError:
            pass

    # Try to find raw JSON object or array
    for pattern in [r'\{.*\}', r'\[.*\]']:
        matches = re.findall(pattern, text, re.DOTALL)
        for match in matches:
            try:
                json.loads(match)
                return match
            except json.JSONDecodeError:
                continue

    return None


def format_number(n: float, precision: int = 3) -> str:
    """Format a number with appropriate precision."""
    if n is None:
        return "N/A"
    if abs(n) < 0.001:
        return f"{n:.2e}"
    if abs(n) >= 1000:
        return f"{n:.0f}"
    return f"{n:.{precision}f}"


def p_value_stars(p: float) -> str:
    """Convert p-value to significance stars."""
    if p is None:
        return ""
    if p < 0.001:
        return "***"
    if p < 0.01:
        return "**"
    if p < 0.05:
        return "*"
    return ""
