"""Template token parsing and rendering for export output."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass

TOKEN_PATTERN = re.compile(r"<([^<>]+)>")


@dataclass(slots=True)
class RenderContext:
    word: str
    fields: dict[str, str]
    metrics: dict[str, str | int | float]


def count_meanings(value: str) -> int:
    if not value.strip():
        return 0
    normalized = value.replace(";", "\n").replace(",", "\n")
    return len([part for part in (segment.strip() for segment in normalized.splitlines()) if part])


def longest_sentence_chars(value: str) -> int:
    lines = [line.strip() for line in value.splitlines() if line.strip()]
    if not lines:
        return 0
    return max(len(line) for line in lines)


def line_estimate(text: str, chars_per_line: int) -> int:
    if chars_per_line <= 0:
        return 0
    lines = [line for line in text.splitlines() if line.strip()]
    if not lines:
        return 0
    return sum(max(1, math.ceil(len(line) / chars_per_line)) for line in lines)


def extract_tokens(template_text: str) -> set[str]:
    return set(TOKEN_PATTERN.findall(template_text))


def validate_template(template_text: str, available_fields: set[str], available_metrics: set[str]) -> list[str]:
    errors: list[str] = []
    for token in extract_tokens(template_text):
        if token == "WORD":
            continue
        if token.startswith("Field:"):
            field_name = token.split(":", 1)[1]
            if field_name not in available_fields:
                errors.append(f"Unknown field token <{token}>.")
            continue
        if token.startswith("Metric:"):
            metric_name = token.split(":", 1)[1]
            if metric_name not in available_metrics:
                errors.append(f"Unknown metric token <{token}>.")
            continue
        errors.append(f"Unknown token <{token}>.")
    return errors


def render_template(template_text: str, context: RenderContext, trim_empty_lines: bool) -> str:
    def _replace(match: re.Match[str]) -> str:
        token = match.group(1)
        if token == "WORD":
            return str(context.word)
        if token.startswith("Field:"):
            field_name = token.split(":", 1)[1]
            return str(context.fields.get(field_name, ""))
        if token.startswith("Metric:"):
            metric_name = token.split(":", 1)[1]
            return str(context.metrics.get(metric_name, ""))
        return ""

    rendered = TOKEN_PATTERN.sub(_replace, template_text)
    if not trim_empty_lines:
        return rendered
    lines = [line for line in rendered.splitlines() if line.strip()]
    return "\n".join(lines)
