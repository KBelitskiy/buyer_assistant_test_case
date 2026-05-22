# Stage 2 Structured Output Metrics

Дата прогона: 2026-05-22.

## Commands

```bash
python3 -m unittest discover -s tests -v
/opt/anaconda3/bin/python3.12 -m unittest discover -s tests -v
python3 src/pipeline.py --limit 5 --output outputs/stage2_limit5_predictions.jsonl
python3 src/pipeline.py --output outputs/stage2_structured_predictions.jsonl
python3 src/evaluate.py --predictions outputs/stage2_structured_predictions.jsonl
```

## Technical Validation

```text
rows 108
missing 0
all_zero False
invalid_reason_shape 0
invalid_evidence_shape 0
```

## Metrics

```text
Разметка: 108 примеров. Валидных предиктов: 108.

Score metrics
exact match accuracy = 0.009  (1/108)
mean absolute error = 22.528
median absolute error = 10.000
max absolute error = 82
errors >= 25 = 0.269  (29/108)
errors >= 50 = 0.194  (21/108)

Exact score distribution
score   0: exact= 0/30
score   8: exact= 0/3
score  10: exact= 0/7
score  15: exact= 0/16
score  18: exact= 0/1
score  20: exact= 0/2
score  25: exact= 0/6
score  35: exact= 0/9
score  72: exact= 0/2
score  82: exact= 0/2
score  95: exact= 1/30

Reason metrics
reason precision = 0.350
reason recall = 0.356
reason f1 = 0.353
critical reason recall = 0.041
critical overrate rate = 0.327
```

## Interpretation

Structured output fixed the technical parse failure: predictions are no longer all `0`, and every row has `prediction`, `reason_codes`, and `evidence`.

Exact match accuracy fell versus baseline because the baseline got all 30 gold-zero examples correct by accident. Other metrics improved: MAE dropped from `37.176` to `22.528`, severe errors dropped from `0.454` to `0.269`, very severe errors dropped from `0.315` to `0.194`, and reason F1 rose from `0.000` to `0.353`.

The remaining large issue is expected for Stage 2: the model still sees only `question + answer`, so it often trusts answer text and misses product-level violations.

