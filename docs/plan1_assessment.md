# PLAN1 Assessment

Source: `/Users/vasilevskiy_mv/Downloads/PLAN1.md`.

## Fit

PLAN1 fits the current project state well.

- Stage 3 is already complete: products are passed to the model, leakage is tested, and full-context metrics are saved.
- Stage 4 is technically and documentarily complete: anchors, schema validation, rubric prompt, `--ids`, targeted run, and metrics are saved.
- The next useful work is Stage 5 error analysis and one targeted prompt iteration, not repeating Stage 4 or running all 108 cases again.

## Accepted Ideas

- Use Stage 4 targeted errors as the starting point for Stage 5.
- Treat `products_contradict_answer` overuse as a primary prompt defect.
- Clarify that missing or generic `answer` text is not a problem when `products` satisfy the request.
- Strengthen exact-query pollution: exact requests with similar wrong products should be scored low, usually `35` or below.
- Protect good broad/category matches from unnecessary penalties.
- Use targeted `--ids` slices for intermediate live checks.
- Defer the next full 108-case run until a final candidate, unless explicitly approved.

## Caution

The suggested Stage 5 prompt iteration must remain prompt-only. Python must not inspect product names, reason about categories, remap scores, or override reason codes.

## Incorporated Into

- [stage_5_error_analysis.md](stage_5_error_analysis.md)
- [stage_6_final_report.md](stage_6_final_report.md)
- [sdd_index.md](sdd_index.md)

