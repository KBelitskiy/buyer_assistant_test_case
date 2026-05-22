# Stage 0: SDD Artifacts

## Goal

Create a documented SDD structure that makes each future implementation stage independently understandable and verifiable.

## Implementation Scope

- Create `docs/sdd_index.md`.
- Create one stage file for each planned implementation stage.
- Link baseline metrics, the strategic improvement plan, and all stage files from the index.
- Use a shared per-stage template:
  - `Goal`
  - `Implementation Scope`
  - `Out of Scope`
  - `Tests`
  - `Acceptance Criteria`
  - `Execution Notes`
  - `Metrics`

## Out of Scope

- Changing `src/pipeline.py`.
- Changing `src/evaluate.py`.
- Running a new live OpenAI API evaluation.
- Replacing or editing `docs/baseline_metrics.md`.

## Tests

- `find docs -maxdepth 1 -type f -print | sort` shows the index, baseline, strategic plan, and all stage files.
- Each stage file contains the required section headings.
- `docs/sdd_index.md` links to all stage files.

## Acceptance Criteria

- All SDD files exist in `docs`.
- The baseline metrics document remains unchanged and available.
- The index explains the working rule: read a stage file before implementation, update it after execution.

## Execution Notes

Completed on 2026-05-22.

Validation commands:

```bash
find docs -maxdepth 1 -type f -print | sort
rg -n "^## (Goal|Implementation Scope|Out of Scope|Tests|Acceptance Criteria|Execution Notes|Metrics)$" docs/stage_*.md
rg -n "stage_[0-6]_.*\\.md|baseline_metrics\\.md|llm_judge_improvement_plan\\.md" docs/sdd_index.md
```

Result:

- `docs/sdd_index.md` exists.
- Stage files `0` through `6` exist.
- Each stage file contains the required template headings.
- The index links to baseline metrics, the strategic improvement plan, and every stage file.

## Metrics

No prediction metrics are expected for this stage because it changes documentation only.
