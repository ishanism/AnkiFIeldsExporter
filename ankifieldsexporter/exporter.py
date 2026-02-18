"""Core analysis/export services decoupled from Qt widgets."""

from __future__ import annotations

from dataclasses import dataclass

from .constants import DEFAULT_CHARS_PER_LINE
from .query_builder import build_search_query
from .template_engine import (
    RenderContext,
    count_meanings,
    line_estimate,
    longest_sentence_chars,
    render_template,
)


@dataclass(slots=True)
class AnalyzerOptions:
    deck_name: str | None
    note_type: str | None
    word_field: str
    sentence_field: str
    meaning_field: str
    selected_states: list[str]
    custom_query: str
    chars_per_line: int = DEFAULT_CHARS_PER_LINE


class ExportService:
    """High-level orchestration around Anki's collection API."""

    def __init__(self, mw):
        self.mw = mw

    def build_query(self, options: AnalyzerOptions) -> str:
        return build_search_query(
            deck_name=options.deck_name,
            note_type=options.note_type,
            selected_states=options.selected_states,
            custom_query=options.custom_query,
        )

    def find_cards(self, options: AnalyzerOptions) -> list[int]:
        query = self.build_query(options)
        return self.mw.col.find_cards(query)

    def card_state_label(self, card) -> str:
        if card.queue == -1:
            return "Suspended"
        if card.queue == -2:
            return "Buried"
        if card.type == 0:
            return "New"
        if card.type == 1:
            return "Learning"
        if card.type == 2:
            return "Review"
        if card.type == 3:
            return "Relearning"
        return "Unknown"

    def row_for_card(self, card, options: AnalyzerOptions) -> dict[str, str | int]:
        note = card.note()
        field_names = set(note.keys())
        word = str(note[options.word_field]) if options.word_field in field_names else ""
        sentence = str(note[options.sentence_field]) if options.sentence_field in field_names else ""
        meaning = str(note[options.meaning_field]) if options.meaning_field in field_names else ""

        meaning_count = count_meanings(meaning)
        longest = longest_sentence_chars(sentence)
        lines = line_estimate(sentence, options.chars_per_line)

        return {
            "Word": word,
            "State": self.card_state_label(card),
            "Meanings": meaning_count,
            "Longest": longest,
            "Lines": lines,
            "Deck": self.mw.col.decks.name(card.did),
            "NoteType": note.note_type()["name"],
            "Sentence": sentence,
            "Meaning": meaning,
        }

    def rows_for_options(self, options: AnalyzerOptions) -> list[dict[str, str | int]]:
        cids = self.find_cards(options)
        rows = []
        for cid in cids:
            card = self.mw.col.get_card(cid)
            rows.append(self.row_for_card(card, options))
        return rows

    def render_markdown(self, rows: list[dict[str, str | int]], template_text: str, trim_empty_lines: bool) -> str:
        rendered_rows: list[str] = []
        for row in rows:
            context = RenderContext(
                word=str(row["Word"]),
                fields={
                    "Word": str(row["Word"]),
                    "Sentence": str(row["Sentence"]),
                    "Meaning": str(row["Meaning"]),
                },
                metrics={
                    "MeaningCount": row["Meanings"],
                    "LongestSentenceChars": row["Longest"],
                    "LineEstimate": row["Lines"],
                    "CardState": row["State"],
                    "Deck": row["Deck"],
                    "NoteType": row["NoteType"],
                },
            )
            rendered_rows.append(render_template(template_text, context, trim_empty_lines))
        return "\n\n---\n\n".join(rendered_rows)
