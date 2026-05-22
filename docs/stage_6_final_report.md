# Stage 6: Final Report

## Goal

Produce a concise final account of what improved, why it improved, what remains wrong, and what should be done next.

## Implementation Scope

- Summarize final quality against baseline.
- Use the next full 108-case run only for the selected final candidate, not for every intermediate prompt iteration.
- Explain the main baseline failure modes.
- List recovered human-labeling rules.
- Describe remaining judge errors.
- Describe the next two hours of work.
- Link final predictions and final metrics.

## Out of Scope

- New prompt or code changes after final metrics are selected.
- Re-running baseline.
- Replacing the baseline metrics document.

## Tests

- Final candidate is selected after Stage 5 targeted acceptance passes or after explicit approval to stop early.
- Final predictions file contains 108 rows.
- Every final prediction row has `id`, `prediction`, `reason_codes`, and `evidence`.
- `python3 src/evaluate.py --predictions <final>` runs successfully.
- Final report links baseline metrics and final metrics.
- Final report includes remaining errors and next steps.

## Acceptance Criteria

- `docs/final_report.md` exists.
- Final metrics are stated clearly and compared to baseline.
- The report explains both technical fixes and judging-quality fixes.
- The report names what was intentionally not done.
- The report states that intermediate full runs were avoided to preserve API budget.

## Execution Notes

PLAN1 incorporated on 2026-05-22: reserve the next full 108-case run for the final candidate unless explicitly approved earlier.

Completed on 2026-05-22.

Commands:

```bash
python3 -m unittest discover -s tests -v
/opt/anaconda3/bin/python3.12 -m unittest discover -s tests -v
python3 src/pipeline.py --output outputs/final_predictions.jsonl
python3 src/evaluate.py --predictions outputs/final_predictions.jsonl
```

Results:

- 24 unit tests passed on system Python 3.9.
- 24 unit tests passed on Python 3.12.
- Final predictions file contains 108 rows.
- All final prediction rows contain `id`, `prediction`, `reason_codes`, and `evidence`.
- All final scores use allowed score anchors.
- Final report created: [final_report.md](final_report.md).

## Metrics

Final metrics are recorded in [final_metrics.md](final_metrics.md).
