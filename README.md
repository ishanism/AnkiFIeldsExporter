# AnkiFIeldsExporter

Anki add-on for analyzing note fields and exporting Markdown with card-state filtering and templates.

## Features

- Deck + note type filters
- Card state filtering (All/New/Learning/Review/Due Today/Suspended/Buried)
- Optional custom Anki search query
- Template-driven export with tokens:
  - `<WORD>`
  - `<Field:...>`
  - `<Metric:MeaningCount>`
  - `<Metric:LongestSentenceChars>`
  - `<Metric:LineEstimate>`
  - `<Metric:CardState>`
  - `<Metric:Deck>`
  - `<Metric:NoteType>`
- Live template preview + validation
- Markdown export

## Add-on entrypoint

The plugin entrypoint is `ankifieldsexporter/__init__.py`.

After loading the add-on, use:

`Tools -> Field Analyzer`

## Product Requirements

Detailed PRD:

- `docs/PRD.md`
