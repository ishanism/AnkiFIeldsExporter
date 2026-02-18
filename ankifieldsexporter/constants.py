"""Shared constants for Anki Fields Exporter."""

STATE_QUERY_MAP = {
    "new": "is:new",
    "learning": "is:learn",
    "review": "is:review",
    "due_today": "prop:due=0",
    "suspended": "is:suspended",
    "buried": "is:buried",
}

STATE_LABELS = {
    "all": "All",
    "new": "New",
    "learning": "Learning",
    "review": "Review",
    "due_today": "Due Today",
    "suspended": "Suspended",
    "buried": "Buried",
}

DEFAULT_TEMPLATE = "<WORD>, <Metric:MeaningCount> meanings\n<Field:Sentence>"
DEFAULT_CHARS_PER_LINE = 40
