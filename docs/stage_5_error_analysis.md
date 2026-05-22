# Stage 5: Error Analysis

## Goal

Understand remaining disagreements with human labels and use them to improve prompt and context assembly without moving judging logic into Python.

## Implementation Scope

- Compare current metrics with `docs/baseline_metrics.md`.
- Use [stage4_targeted_metrics.md](stage4_targeted_metrics.md) as the immediate error-analysis starting point.
- Group errors by reason-code and label family.
- Inspect examples for:
  - hard constraints
  - unsafe or diet risks
  - exact query pollution
  - wrong intent versus low coverage
  - answer/product contradictions
  - overrating critical failures
  - underrating good matches
- Document prompt changes motivated by observed errors.
- Run one prompt-only iteration against a targeted slice before considering a full run.

## Accepted PLAN1 Adjustments

- Do not repeat Stage 4 from scratch.
- Start Stage 5 from the targeted Stage 4 failures already observed:
  - `products_contradict_answer` is overused when the answer is merely generic or incomplete.
  - Good broad/category matches can be incorrectly penalized, as in `case_002`.
  - Exact-query pollution can be scored too generously, as in `case_005`.
  - Missing mention in `answer` can be incorrectly treated as a product-quality issue.
- Prompt-only fixes to test:
  - Use `products_contradict_answer` only when the text explicitly promises a property that products violate.
  - Do not penalize missing `answer` details if `products` cover the request.
  - For exact product requests, similar-but-wrong products should usually lead to `exact_query_polluted` and `35` or lower.
  - For broad category requests, use `good_match` when constraints are respected and products are relevant.

## Targeted Slice

Use targeted `--ids` runs for Stage 5. Start with this 15-case slice:

```text
case_001,case_002,case_004,case_005,case_014,
case_019,case_028,case_031,case_037,case_040,
case_045,case_068,case_073,case_079,case_080
```

Coverage:

- Existing Stage 4 targeted set: `case_001`, `case_002`, `case_004`, `case_005`, `case_014`, `case_079`.
- Good matches: `case_019`, `case_045`, `case_068`, `case_073`.
- Wrong intent: `case_028`, `case_040`.
- Products contradict answer / hard constraint: `case_031`.
- Partial but useful: `case_037`.
- Unsafe or diet risk: `case_080`.

## Out of Scope

- Adding product keyword heuristics in Python.
- Manually overriding predictions after model output.
- Optimizing only exact match while ignoring reason quality.
- Overwriting baseline predictions or baseline metrics.

## Tests

- `evaluate.py` runs successfully on the current predictions file.
- Current predictions contain no technically invalid rows.
- Error grouping script or manual process can produce at least five representative examples.
- Metrics are compared against baseline exact accuracy, MAE, reason F1, and critical reason recall.
- Any prompt change after error analysis is followed by unit tests and a targeted live metrics snapshot.
- Stage 5 targeted run uses `--ids`, not full 108-case execution.
- Targeted predictions use score anchors only.

## Acceptance Criteria

- `docs/error_analysis.md` or this file contains grouped error findings.
- Each proposed prompt iteration names the error type it targets.
- No implementation introduces Python-side judging logic.
- Targeted metrics after iteration are recorded and compared with the prior stage.
- Full 108-case evaluation is reserved for the final candidate unless explicitly approved.
- `products_contradict_answer` is not emitted on the targeted slice unless there is an explicit answer/product conflict.
- Exact-query pollution cases do not receive high anchors `72`, `82`, or `95`.
- Good broad/category matches are not penalized only because the answer text is short or generic.
- Reason F1 and critical recall on the targeted slice are not worse than Stage 4 targeted metrics.

## Execution Notes

PLAN1 reviewed and incorporated on 2026-05-22. See [plan1_assessment.md](plan1_assessment.md).

Completed targeted Stage 5 work on 2026-05-22.

Implemented prompt-only changes:

- Narrowed `products_contradict_answer`.
- Protected good category matches from answer-completeness penalties.
- Strengthened exact-query pollution scoring.
- Added reason-priority guidance for hard constraints, wrong intent, and partial child-product matches.

Commands run:

```bash
python3 -m unittest discover -s tests -v
/opt/anaconda3/bin/python3.12 -m unittest discover -s tests -v
python3 src/pipeline.py --ids case_001,case_002,case_004,case_005,case_014,case_019,case_028,case_031,case_037,case_040,case_045,case_068,case_073,case_079,case_080 --output outputs/stage5_targeted_predictions.jsonl
python3 src/evaluate.py --predictions outputs/stage5_targeted_predictions.jsonl
python3 src/pipeline.py --ids case_002,case_004,case_014,case_037 --output outputs/stage5_v4_check_predictions.jsonl
python3 src/evaluate.py --predictions outputs/stage5_v4_check_predictions.jsonl
```

Full 108-case evaluation was not run.

Findings are recorded in [error_analysis.md](error_analysis.md).

## Metrics

Targeted metrics are recorded in [stage5_targeted_metrics.md](stage5_targeted_metrics.md). A full run is deferred until final-candidate approval.
