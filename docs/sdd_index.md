# SDD Index

## Purpose

This folder stores the working specification for improving the LLM judge. Each stage has its own file so it can be validated independently before implementation and updated after execution.

## Source Documents

- [Improvement plan](llm_judge_improvement_plan.md)
- [Baseline metrics](baseline_metrics.md)
- [PLAN1 assessment](plan1_assessment.md)

## Stages

| Stage | File | Main outcome |
| --- | --- | --- |
| 0 | [stage_0_sdd_artifacts.md](stage_0_sdd_artifacts.md) | SDD documentation structure is present and linked. |
| 1 | [stage_1_test_infrastructure.md](stage_1_test_infrastructure.md) | Unit-test foundation and Python compatibility are in place. |
| 2 | [stage_2_structured_output.md](stage_2_structured_output.md) | The judge returns validated structured predictions instead of parse-driven zeroes. |
| 3 | [stage_3_full_context.md](stage_3_full_context.md) | The model sees products, prices, and weights without golden-field leakage. |
| 4 | [stage_4_rubric_and_score_anchors.md](stage_4_rubric_and_score_anchors.md) | The prompt uses the labeling rubric, allowed reason codes, and score anchors. |
| 5 | [stage_5_error_analysis.md](stage_5_error_analysis.md) | Errors are grouped, measured, and used for prompt iteration. |
| 6 | [stage_6_final_report.md](stage_6_final_report.md) | Final quality, residual errors, and next steps are documented. |

## Working Rule

Before implementing a stage, read its stage file and the baseline metrics. After implementing a stage, update that same stage file with commands, test results, issues found, and metrics when predictions changed.

## Validation Rules

- Each stage starts with tests or a test contract.
- Unit tests must not call the OpenAI API.
- Live runs are separate from unit tests and are recorded in `docs`.
- Intermediate live runs should use targeted `--ids` slices instead of all 108 cases unless a stage explicitly needs a full-run metric.
- Stage metrics are appended to the relevant stage file or to a clearly named metrics file.
- `docs/baseline_metrics.md` is never overwritten.
- Baseline predictions are not treated as final predictions.
