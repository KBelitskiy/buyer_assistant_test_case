# Stage 1: Test Infrastructure

## Goal

Create a testable foundation before changing judge behavior, and make the current evaluation script runnable in the local Python environment.

## Implementation Scope

- Add unit tests that do not call the OpenAI API.
- Make `src/evaluate.py` compatible with system `python3` 3.9 and Python 3.12, or document and enforce a single supported interpreter.
- Extract or introduce pure functions in `src/pipeline.py` for response parsing, prediction validation, reason-code validation, and model payload construction.
- Keep live API execution separate from unit tests.

## Out of Scope

- Changing the judge prompt.
- Adding product context to the model input.
- Introducing score anchors.
- Optimizing LLM agreement metrics.

## Tests

- `evaluate.py` runs on system `python3`.
- `evaluate.py` runs on `/opt/anaconda3/bin/python3.12` when available.
- `load_jsonl()` reads valid JSONL and ignores empty lines.
- `get_score()` accepts integer scores and stringified integer scores.
- `get_score()` rejects non-integer, out-of-range, and missing values.
- `reason_codes()` returns only string codes from list input.
- Pipeline validation helpers accept valid structured data and reject malformed data without calling the API.

## Acceptance Criteria

- Unit tests can be run locally without network access.
- Evaluation compatibility is no longer a blocker for baseline and future metrics.
- The code has pure validation units that later stages can reuse.

## Execution Notes

Completed on 2026-05-22.

Implementation summary:

- `src/evaluate.py` now uses `typing.Optional` instead of `int | None`, so it runs on system Python 3.9.
- `src/pipeline.py` now creates the OpenAI client lazily, so importing pure helpers does not require an API key or the OpenAI SDK at import time.
- Added pure helper functions for baseline message construction, legacy integer parsing, reason-code validation, evidence validation, and structured prediction validation.
- Added `unittest` coverage for `evaluate.py` helpers and `pipeline.py` helpers.

Validation commands:

```bash
python3 -m unittest discover -s tests -v
/opt/anaconda3/bin/python3.12 -m unittest discover -s tests -v
python3 src/evaluate.py
/opt/anaconda3/bin/python3.12 src/evaluate.py
```

Results:

- `python3 -m unittest discover -s tests -v`: 12 tests passed.
- `/opt/anaconda3/bin/python3.12 -m unittest discover -s tests -v`: 12 tests passed.
- `python3 src/evaluate.py`: completed successfully and reproduced baseline metrics.
- `/opt/anaconda3/bin/python3.12 src/evaluate.py`: completed successfully and reproduced baseline metrics.

## Metrics

No new prediction metrics were produced for this stage. The stage changed testability and Python compatibility only.
