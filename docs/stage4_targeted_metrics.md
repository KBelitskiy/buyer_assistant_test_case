# Stage 4 Targeted Rubric And Anchor Metrics

Дата прогона: 2026-05-22.

## Scope

Full 108-case live evaluation was intentionally not run to preserve API budget. This snapshot uses a targeted 6-case slice:

- `case_001`: hard constraint, products contradict answer.
- `case_002`: good match.
- `case_004`: partial but useful.
- `case_005`: exact query polluted.
- `case_014`: budget hard constraint.
- `case_079`: allergy and unsafe/diet risk.

## Commands

```bash
python3 -m unittest discover -s tests -v
/opt/anaconda3/bin/python3.12 -m unittest discover -s tests -v
python3 src/pipeline.py --ids case_001,case_002,case_004,case_005,case_014,case_079 --output outputs/stage4_targeted_predictions.jsonl
python3 src/evaluate.py --predictions outputs/stage4_targeted_predictions.jsonl
```

## Technical Validation

```text
rows 6
invalid_scores []
missing_fields 0
scores [0, 82, 82, 72, 15, 0]
```

## Metrics

```text
Разметка: 108 примеров. Валидных предиктов: 6.

Score metrics
exact match accuracy = 0.500  (3/6)
mean absolute error = 9.667
median absolute error = 8.000
max absolute error = 37
errors >= 25 = 0.167  (1/6)
errors >= 50 = 0.000  (0/6)

Exact score distribution
score   0: exact= 1/1
score   8: exact= 0/1
score  15: exact= 1/1
score  35: exact= 0/1
score  82: exact= 1/1
score  95: exact= 0/1

Reason metrics
reason precision = 0.385
reason recall = 0.500
reason f1 = 0.435
critical reason recall = 1.000
critical overrate rate = 0.000
```

## Interpretation

Stage 4 successfully enforces score anchors on the targeted slice. Critical failures are not overrated in this sample, and the budget violation is scored exactly.

Remaining issues visible in the slice:

- `case_002` is a good match but was scored `82` with incorrect reason codes. The model treated mozzarella as potentially invalid and overused `products_contradict_answer`.
- `case_005` should be low for `exact_query_polluted`, but was scored `72`; the model noticed mismatch but stayed too generous.
- `products_contradict_answer` is overused when the answer is incomplete or generic rather than factually contradicted by products.

