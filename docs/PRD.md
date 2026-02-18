# Product Requirements Document (PRD)

## Project
Anki Fields Exporter

## Purpose
Provide targeted, template-driven exports from Anki that help users plan handwriting/study space and optimize review workflow.

---

## 1. Problem Statement
Current analysis/export workflows are too broad when they ignore card state and too rigid when output format is fixed.

Users need to:
- Filter by meaningful study state (e.g., New, Learning, Review, Suspended, Buried, Due Today).
- Export with customizable, reusable templates (especially for Markdown, with PDF support following).

---

## 2. Goals
1. Add first-class **card state filtering** to analysis/export.
2. Add first-class **template engine** for export rendering.
3. Keep MVP implementation simple, deterministic, and performant by relying on Anki search syntax and plain token substitution.

---

## 3. Scope

### 3.1 In Scope (MVP)
- Card state multi-select filters:
  - All (default)
  - New
  - Learning
  - Review
  - Due Today
  - Suspended
  - Buried
- Optional custom Anki search query input.
- Template syntax with plain placeholders:
  - `<WORD>`
  - `<Field:FIELD_NAME>`
  - `<Metric:MeaningCount>`
  - `<Metric:LongestSentenceChars>`
  - `<Metric:LineEstimate>`
  - `<Metric:CardState>`
  - `<Metric:Deck>`
  - `<Metric:NoteType>`
- Multiline template rendering.
- Unknown token validation for template preview.
- Markdown export driven by template.

### 3.2 Out of Scope (MVP)
- Template loops (`<ForEach:...>`)
- Template functions (`StripHTML`, `Truncate`, etc.)
- Advanced PDF style editor (font/margins/CSS settings UI)

---

## 4. Functional Requirements

### 4.1 Card State Filter UI
Add a card-state filter section with multi-select checkboxes:
- [ ] New
- [ ] Learning
- [ ] Review
- [ ] Due Today
- [ ] Suspended
- [ ] Buried
- [x] All (default)

Behavior:
- "All" is selected by default.
- Selecting a specific state deselects "All".
- If all specific states are deselected, fallback to "All".
- Multiple states can be selected simultaneously.

### 4.2 Card State Query Mapping
Use Anki search syntax via `mw.col.find_cards(search_query)`.

Mapping:
- New → `is:new`
- Learning → `is:learn`
- Review → `is:review`
- Due Today → `prop:due=0`
- Suspended → `is:suspended`
- Buried → `is:buried`

Base query composition order:
1. Deck filter (if chosen)
2. Note type filter (if chosen)
3. State filters (OR-grouped when multi-selected)
4. Custom query (AND with the composed query)

Example:
- Deck: German
- States: Review + Due Today
- Custom: `prop:ivl<5`

Final query shape:
`deck:German (is:review OR prop:due=0) prop:ivl<5`

### 4.3 Card State Semantics
State labels must align with Anki card data:
- `card.type`: 0 New, 1 Learning, 2 Review, 3 Relearning
- Queue shortcuts:
  - `card.queue == -1` suspended
  - `card.queue == -2` buried

Where applicable in output, `Metric:CardState` displays:
- New / Learning / Review / Relearning / Suspended / Buried

### 4.4 Template Engine (MVP)
Template is rendered once per exported row/card.

#### 4.4.1 Tokens
- `<WORD>`: extracted word value (or selected word field)
- `<Field:Front>` etc.: raw field value by exact field name
- `<Metric:...>`: computed metrics

#### 4.4.2 Rendering Rules
- Preserve line breaks exactly as entered.
- Unknown token: show validation error in preview; block export until fixed.
- Option: `Trim empty lines` (on/off).

#### 4.4.3 Metrics Available in MVP
- MeaningCount
- LongestSentenceChars
- LineEstimate
- CardState
- Deck
- NoteType

### 4.5 Export Flow
1. User selects deck, optional note type, fields.
2. User selects card states and/or custom search query.
3. User chooses template.
4. User previews rendered output.
5. User exports to Markdown.

---

## 5. UX Requirements

### 5.1 Main Flow
- Tools → Field Analyzer
- Select deck / note type / fields
- Select card states
- (Optional) enter custom query
- Analyze / Export

### 5.2 Template Preview
Preview panel must include:
- Rendered text for one sample card
- Validation feedback
- Sample card selector (next/previous or dropdown)

### 5.3 Output Example
| Word | State | Meanings | Longest | Lines |
|------|-------|----------|---------|-------|
| sein | New | 2 | 63 | 2 |
| haben | Review | 2 | 40 | 1 |

---

## 6. Performance Requirements
- Must use `mw.col.find_cards(search_query)` instead of manual full-collection loops.
- Query should be composed once, then resolved by Anki DB/indexes.
- Filtering by narrow states (e.g., New only) should materially reduce workload.

---

## 7. Acceptance Criteria

### 7.1 Card State Filtering
- User can select one or many states.
- Analysis/export only includes cards matching selected states.
- "All" returns behavior equivalent to no state restriction.
- Custom query can be combined with states without breaking query parsing.

### 7.2 Template Rendering
- Tokens resolve correctly for valid fields/metrics.
- Unknown tokens produce clear errors before export.
- Multiline templates preserve spacing.
- Trim-empty-lines option behaves predictably.

### 7.3 Markdown Export
- Export file reflects rendered template content per row/card.
- Export respects selected deck/note type/state/query filters.

---

## 8. MVP Rollout Plan
1. Implement card-state filter UI + query builder.
2. Implement template parser (plain token substitution only).
3. Add preview + validation.
4. Release Markdown export with template support.
5. Gather usage feedback before v2 features.

---

## 9. v2 Backlog
- Loop blocks: `<ForEach:Extract:Sentences>...<EndForEach>`
- Functions: `<Func:StripHTML(...)>`, `<Func:Truncate(...)>`, `<Func:Wrap(...)>`
- Template library (save/load per deck/note type/export type)
- PDF pipeline (Markdown → HTML → PDF) + CSS customization
- Extra metrics: interval/ease/lapses/leech indicators

---

## 10. Strategic Value
This feature set upgrades the tool from a simple formatter to a study-load optimizer:
- Targeted by card state
- Flexible by template
- Scalable through native Anki query semantics
