# Baseline metrics

Дата прогона: 2026-05-22.

## Команды

```bash
python3 src/pipeline.py
/opt/anaconda3/bin/python3.12 src/evaluate.py
```

`src/evaluate.py` не запускается на системном `python3` 3.9.6 из-за синтаксиса `int | None`, поэтому baseline evaluation выполнен через Python 3.12.

## Результат

Текущий baseline pipeline вернул `prediction=0` для всех 108 кейсов. Это связано не только с качеством prompt, но и с хрупким парсингом: `judge()` ожидает, что LLM вернет ровно целое число, а при любом другом формате возвращает `0`.

```text
Разметка: 108 примеров. Валидных предиктов: 108.

Score metrics
exact match accuracy = 0.278  (30/108)
mean absolute error = 37.176
median absolute error = 15.000
max absolute error = 95
errors >= 25 = 0.454  (49/108)
errors >= 50 = 0.315  (34/108)

Exact score distribution
score   0: exact=30/30
score   8: exact= 0/3
score  10: exact= 0/7
score  15: exact= 0/16
score  18: exact= 0/1
score  20: exact= 0/2
score  25: exact= 0/6
score  35: exact= 0/9
score  72: exact= 0/2
score  82: exact= 0/2
score  95: exact= 0/30

Reason metrics
reason precision = 0.000
reason recall = 0.000
reason f1 = 0.000
critical reason recall = 0.000
critical overrate rate = 0.000
```

## Baseline artifacts

- Predictions: `outputs/predictions.jsonl`
- Improvement plan: `docs/llm_judge_improvement_plan.md`
