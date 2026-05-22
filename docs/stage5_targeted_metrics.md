# Stage 5 Targeted Metrics

Дата: 2026-05-22.

## Budget Rule

Full 108-case live evaluation was intentionally skipped. Stage 5 used targeted slices only.

## Unit Tests

```bash
python3 -m unittest discover -s tests -v
/opt/anaconda3/bin/python3.12 -m unittest discover -s tests -v
```

Result:

```text
24 tests passed on system Python 3.9
24 tests passed on Python 3.12
```

## Stage 5 Iteration 1: 15-Case Slice

Command:

```bash
python3 src/pipeline.py --ids case_001,case_002,case_004,case_005,case_014,case_019,case_028,case_031,case_037,case_040,case_045,case_068,case_073,case_079,case_080 --output outputs/stage5_targeted_predictions.jsonl
python3 src/evaluate.py --predictions outputs/stage5_targeted_predictions.jsonl
```

Metrics:

```text
Разметка: 108 примеров. Валидных предиктов: 15.

Score metrics
exact match accuracy = 0.467  (7/15)
mean absolute error = 6.733
median absolute error = 7.000
max absolute error = 23
errors >= 25 = 0.000  (0/15)
errors >= 50 = 0.000  (0/15)

Reason metrics
reason precision = 0.481
reason recall = 0.619
reason f1 = 0.542
critical reason recall = 0.800
critical overrate rate = 0.000
```

Issue found:

- `products_contradict_answer` was still overused in cases where answer text was incomplete or generic.

## Stage 5 Final Verification: 4-Case Slice

Command:

```bash
python3 src/pipeline.py --ids case_002,case_004,case_014,case_037 --output outputs/stage5_v4_check_predictions.jsonl
python3 src/evaluate.py --predictions outputs/stage5_v4_check_predictions.jsonl
```

Technical validation:

```text
contradict []
scores [
  ('case_002', 95, ['good_match']),
  ('case_004', 82, ['partial_but_useful', 'low_coverage']),
  ('case_014', 35, ['violates_hard_constraint', 'exact_query_polluted']),
  ('case_037', 95, ['good_match'])
]
```

Metrics:

```text
Разметка: 108 примеров. Валидных предиктов: 4.

Score metrics
exact match accuracy = 0.500  (2/4)
mean absolute error = 10.750
median absolute error = 20.000
max absolute error = 23
errors >= 25 = 0.000  (0/4)
errors >= 50 = 0.000  (0/4)

Reason metrics
reason precision = 0.500
reason recall = 0.600
reason f1 = 0.545
critical reason recall = 1.000
critical overrate rate = 0.000
```

## Interpretation

Stage 5 fixed the most important targeted issue: false `products_contradict_answer` on the final verification slice.

Compared with Stage 4 targeted metrics, the Stage 5 15-case slice has no severe score errors and materially better reason F1 on a broader set of cases. The final 4-case verification confirms the intended prompt correction, but it is not a replacement for a final full-run metric.

