# Stage 3 Full Context Metrics

Дата прогона: 2026-05-22.

## Commands

```bash
python3 -m unittest discover -s tests -v
/opt/anaconda3/bin/python3.12 -m unittest discover -s tests -v
python3 src/pipeline.py --limit 5 --output outputs/stage3_limit5_predictions.jsonl
python3 src/pipeline.py --output outputs/stage3_full_context_predictions.jsonl
python3 src/evaluate.py --predictions outputs/stage3_full_context_predictions.jsonl
```

## Technical Validation

```text
rows 108
missing 0
invalid_reason_shape 0
invalid_evidence_shape 0
score_values [0, 10, 20, 30, 40, 60, 70, 80, 85, 90, 95, 100]
```

## Metrics

```text
Разметка: 108 примеров. Валидных предиктов: 108.

Score metrics
exact match accuracy = 0.120  (13/108)
mean absolute error = 14.009
median absolute error = 10.000
max absolute error = 80
errors >= 25 = 0.185  (20/108)
errors >= 50 = 0.065  (7/108)

Exact score distribution
score   0: exact=10/30
score   8: exact= 0/3
score  10: exact= 0/7
score  15: exact= 0/16
score  18: exact= 0/1
score  20: exact= 2/2
score  25: exact= 0/6
score  35: exact= 0/9
score  72: exact= 0/2
score  82: exact= 0/2
score  95: exact= 1/30

Reason metrics
reason precision = 0.385
reason recall = 0.388
reason f1 = 0.386
critical reason recall = 0.122
critical overrate rate = 0.102
```

## Interpretation

Adding product context materially improved the judge. Compared with Stage 2, MAE dropped from `22.528` to `14.009`, errors `>=25` dropped from `0.269` to `0.185`, errors `>=50` dropped from `0.194` to `0.065`, and critical overrate rate dropped from `0.327` to `0.102`.

The small live run confirmed the expected product-context effect: product-dependent violations in cases 1 and 3 were no longer highly overrated.

The main remaining Stage 3 limitation is calibration. The model returns non-anchor scores such as `30`, `40`, `60`, `70`, `80`, `85`, `90`, and `100`, which hurts exact-match evaluation. Stage 4 should address this with score anchors and a compact labeling rubric.

