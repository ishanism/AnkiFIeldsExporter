"""Query composition helpers for Anki search syntax."""

from __future__ import annotations

from typing import Iterable

from .constants import STATE_QUERY_MAP


def quote_if_needed(value: str) -> str:
    if " " in value or '"' in value:
        escaped = value.replace('"', '\\"')
        return f'"{escaped}"'
    return value


def build_search_query(
    deck_name: str | None,
    note_type: str | None,
    selected_states: Iterable[str],
    custom_query: str | None,
) -> str:
    """Compose a valid Anki search query from user-selected filters."""
    clauses: list[str] = []

    if deck_name:
        clauses.append(f"deck:{quote_if_needed(deck_name)}")

    if note_type:
        clauses.append(f"note:{quote_if_needed(note_type)}")

    concrete_states = [state for state in selected_states if state in STATE_QUERY_MAP]
    if concrete_states:
        mapped = [STATE_QUERY_MAP[state] for state in concrete_states]
        if len(mapped) == 1:
            clauses.append(mapped[0])
        else:
            clauses.append(f"({' OR '.join(mapped)})")

    if custom_query and custom_query.strip():
        clauses.append(custom_query.strip())

    return " ".join(clauses).strip()
