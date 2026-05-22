# Stage 3: Full Context

## Goal

Give the LLM judge the factual recommendation context needed by the labeling guide: products, prices, and weights.

## Implementation Scope

- Include `question`, `answer`, and `products` in the model input.
- For each product, include available `title`, `price`, and `weight`.
- Explicitly exclude golden fields from the model input:
  - `label`
  - `reason_codes`
  - `gold_explanation`
- Add or preserve CLI options for cheap iteration:
  - `--limit`
  - `--output`
- Make the prompt state that products are the factual recommendation and answer text is secondary evidence.

## Out of Scope

- Adding score anchors.
- Adding detailed rubric calibration.
- Using examples copied from `data/labeled_cases.jsonl` as few-shot prompt examples.
- Applying Python heuristics to inspect product names for scoring.

## Tests

- Payload builder includes product `title`, `price`, and `weight`.
- Payload builder omits `label`, `reason_codes`, and `gold_explanation`.
- A row with prices preserves numeric prices in model context.
- `--limit 3` writes exactly 3 prediction rows.
- `--output custom.jsonl` writes predictions to the requested path.
- Unit tests use a mock client and do not call the API.

## Acceptance Criteria

- The model input contains enough factual context to judge product-level failures.
- Golden-field leakage is covered by tests.
- Small live run covers at least one product-dependent failure case.
- Full-run metrics are saved and linked from this file.

## Execution Notes

Completed on 2026-05-22.

Implementation summary:

- Added `normalize_products()` to keep only product `title`, `price`, and `weight`.
- Added `build_case_payload()` to prepare model input without golden fields.
- Updated prompt to state that `products` are the factual recommendation and `answer` is secondary evidence.
- Updated `judge()` and prediction writing to pass product context to the model.
- Preserved `--limit` and `--output`.

Validation commands:

```bash
python3 -m unittest discover -s tests -v
/opt/anaconda3/bin/python3.12 -m unittest discover -s tests -v
python3 src/pipeline.py --limit 5 --output outputs/stage3_limit5_predictions.jsonl
python3 src/pipeline.py --output outputs/stage3_full_context_predictions.jsonl
python3 src/evaluate.py --predictions outputs/stage3_full_context_predictions.jsonl
```

Results:

- Unit tests: 21 passed on system Python 3.9.
- Unit tests: 21 passed on Python 3.12.
- Golden-field leakage is covered by tests.
- Small live run covered product-dependent failures in the first 5 cases.
- Full live run produced 108 structured rows.

## Metrics

Full metrics are recorded in [stage3_full_context_metrics.md](stage3_full_context_metrics.md).
