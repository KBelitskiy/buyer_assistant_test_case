# Stage 4: Rubric And Score Anchors

## Goal

Make the LLM judge follow the labeling guide more reproducibly by using compact rubric instructions, allowed reason codes, and calibrated score anchors.

## Implementation Scope

- Add a compact prompt rubric derived from `LABELING_GUIDE.md`.
- Restrict final predictions to score anchors:
  - `0`
  - `8`
  - `10`
  - `15`
  - `18`
  - `20`
  - `25`
  - `35`
  - `72`
  - `82`
  - `95`
- Restrict `reason_codes` to:
  - `good_match`
  - `partial_but_useful`
  - `violates_hard_constraint`
  - `wrong_intent`
  - `low_coverage`
  - `irrelevant_products`
  - `products_contradict_answer`
  - `unsafe_or_diet_risk`
  - `duplicates_or_noise`
  - `exact_query_polluted`
- Require one to three reason codes, with the first code representing the main reason.
- Emphasize key distinctions: hard constraints, unsafe or diet risk, exact query pollution, wrong intent, low coverage, and answer/product contradiction.

## Out of Scope

- Few-shot examples from the labeled dataset.
- Python-side score mapping from free-form model output.
- Manual keyword lists or regex checks for product quality.

## Tests

- Schema or validator accepts only score anchors in anchor mode.
- Prompt snapshot contains all allowed score anchors.
- Prompt snapshot contains all allowed reason codes.
- Non-anchor scores are rejected as technical validation failures.
- Valid anchor predictions pass validation.
- Small targeted live run uses `--ids` and includes high-quality, medium-quality, low-quality, and critical-risk cases.

## Acceptance Criteria

- All full-run predictions use allowed score anchors.
- All full-run reason codes are known codes.
- Reason-code metrics improve from baseline `0.000`.
- Critical reason recall improves from baseline `0.000`.
- Targeted-slice metrics are saved in `docs`.
- Full-run metrics are deferred until the final candidate unless explicitly approved.

## Execution Notes

Completed targeted validation on 2026-05-22.

Implementation summary:

- Added `SCORE_ANCHORS`.
- Changed structured response schema so `prediction` must be one of the score anchors.
- Added `reason_codes` schema limits: 1 to 3 known codes.
- Added compact rubric instructions to the prompt:
  - decision order;
  - strictness rules;
  - score anchor meanings;
  - reason-code distinctions.
- Added tests that prompt text contains all score anchors and allowed reason codes.
- Added tests that non-anchor scores and invalid reason-code counts fail validation.
- Added `--ids` support to run small targeted live slices.

Validation commands:

```bash
python3 -m unittest discover -s tests -v
/opt/anaconda3/bin/python3.12 -m unittest discover -s tests -v
python3 src/pipeline.py --ids case_001,case_002,case_004,case_005,case_014,case_079 --output outputs/stage4_targeted_predictions.jsonl
python3 src/evaluate.py --predictions outputs/stage4_targeted_predictions.jsonl
```

Results:

- Unit tests: 24 passed on system Python 3.9.
- Unit tests: 24 passed on Python 3.12.
- Targeted live run produced 6 structured rows.
- All targeted predictions used score anchors.
- No targeted rows were missing required output fields.
- Full 108-case run was intentionally skipped to preserve API budget.

## Metrics

Targeted metrics are recorded in [stage4_targeted_metrics.md](stage4_targeted_metrics.md).
