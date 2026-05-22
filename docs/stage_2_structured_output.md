# Stage 2: Structured Output

## Goal

Remove the technical baseline failure where non-integer model responses silently become `prediction=0`.

## Implementation Scope

- Keep the first model input minimal: `question` and `answer`.
- Require the model to return structured JSON with:
  - `prediction`
  - `reason_codes`
  - `evidence`
- Use JSON schema response format when supported by the configured API endpoint.
- Use JSON object mode as a fallback only when schema mode is not supported.
- Set `temperature=0`.
- Add limited retry for invalid structured responses.
- Make parse failures explicit instead of converting them into a valid score.

## Out of Scope

- Adding `products` to the prompt.
- Adding score anchors.
- Implementing the full labeling rubric.
- Performing Python-side judging or heuristic score correction.

## Tests

- Valid JSON response parses into the expected prediction object.
- Invalid JSON triggers retry or explicit technical failure.
- Missing required fields are rejected.
- `prediction` outside `0..100` is rejected.
- Unknown `reason_codes` are rejected or marked invalid as technical validation.
- Mock client verifies one output row is written per input row when all responses are valid.
- Small live run with `--limit 5` confirms predictions are not all `0` due to parsing.

## Acceptance Criteria

- No silent fallback to `prediction=0` remains for parse errors.
- Predictions include `reason_codes` and `evidence`.
- Unit tests cover response parsing and validation.
- A structured-output metrics snapshot is saved in `docs` after a full live run.

## Execution Notes

Completed on 2026-05-22.

Implementation summary:

- Replaced free-form numeric output with structured JSON containing `prediction`, `reason_codes`, and `evidence`.
- Added JSON schema response format with JSON object fallback for endpoints that reject schema mode.
- Added `temperature=0`.
- Added structured parsing and validation.
- Added retry for invalid structured responses.
- Removed silent parse fallback from invalid output to `prediction=0`.
- Added `--limit` for small live runs.
- Kept model input minimal: `question + answer`; products are still out of scope for this stage.

Validation commands:

```bash
python3 -m unittest discover -s tests -v
/opt/anaconda3/bin/python3.12 -m unittest discover -s tests -v
python3 src/pipeline.py --limit 5 --output outputs/stage2_limit5_predictions.jsonl
python3 src/pipeline.py --output outputs/stage2_structured_predictions.jsonl
python3 src/evaluate.py --predictions outputs/stage2_structured_predictions.jsonl
```

Results:

- Unit tests: 18 passed on system Python 3.9.
- Unit tests: 18 passed on Python 3.12.
- Small live run produced 5 structured rows.
- Full live run produced 108 structured rows.
- No rows are missing `id`, `prediction`, `reason_codes`, or `evidence`.
- Predictions are no longer all `0`.

## Metrics

Full metrics are recorded in [stage2_structured_metrics.md](stage2_structured_metrics.md).
