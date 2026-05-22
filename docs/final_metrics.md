# Финальные метрики

Дата: 2026-05-22.

## Команды

```bash
python3 -m unittest discover -s tests -v
/opt/anaconda3/bin/python3.12 -m unittest discover -s tests -v
python3 src/pipeline.py --output outputs/final_predictions.jsonl
python3 src/evaluate.py --predictions outputs/final_predictions.jsonl
```

## Техническая валидация

```text
rows 108
missing_fields 0
invalid_scores []
invalid_reason_shape 0
invalid_evidence_shape 0
score_values [0, 15, 25, 35, 72, 82, 95]
```

## Метрики

```text
Разметка: 108 примеров. Валидных предиктов: 108.

Score metrics
exact match accuracy = 0.667  (72/108)
mean absolute error = 7.222
median absolute error = 0.000
max absolute error = 80
errors >= 25 = 0.083  (9/108)
errors >= 50 = 0.046  (5/108)

Exact score distribution
score   0: exact=30/30
score   8: exact= 0/3
score  10: exact= 0/7
score  15: exact= 7/16
score  18: exact= 0/1
score  20: exact= 0/2
score  25: exact= 2/6
score  35: exact= 4/9
score  72: exact= 1/2
score  82: exact= 1/2
score  95: exact=27/30

Reason metrics
reason precision = 0.619
reason recall = 0.650
reason f1 = 0.634
critical reason recall = 0.694
critical overrate rate = 0.020
```

## Сравнение с baseline

| Metric | Baseline | Final |
| --- | ---: | ---: |
| exact match accuracy | 0.278 | 0.667 |
| mean absolute error | 37.176 | 7.222 |
| errors >= 25 | 0.454 | 0.083 |
| errors >= 50 | 0.315 | 0.046 |
| reason F1 | 0.000 | 0.634 |
| critical reason recall | 0.000 | 0.694 |
| critical overrate rate | 0.000* | 0.020 |

`*` Baseline predicted `0` for every row, so critical overrate was trivially zero, not because critical reasoning worked.

## Крупные остаточные ошибки

Кейсы с `abs(label - prediction) >= 25`:

- `case_034`: безлактозный рацион, gold `15`, pred `95`. Судья пропустил обычное молоко как нарушение диетического ограничения.
- `case_043`: свежий салат/зелень, gold `35`, pred `95`. Судья не заметил засорение неизвестными товарами.
- `case_033`: широкий вегетарианский запрос, gold `35`, pred `95`. Судья переоценил бедную выдачу и карточки рецептов.
- `case_009`: широкий запрос `нужен салат`, gold `95`, pred `35`. Судья ошибочно счел салатные миксы плохим покрытием.
- `case_074`: товары для роллов дома, gold `25`, pred `82`. Судья слишком мягко оценил готовые роллы вместо ингредиентов.
- `case_067`: томатная паста, gold `35`, pred `82`. Судья недооценил загрязнение соусом и кетчупом.
- `case_044`: сыр маасдам, gold `35`, pred `82`. Судья недооценил точный запрос, разбавленный другими сырами.
- `case_070`: греческий салат, gold `25`, pred `0`. Ошибка только в строгости: `wrong_intent` найден, но score слишком низкий.
- `case_006`: кето, gold `10`, pred `35`. Судья ошибся с типом риска и слишком мягко оценил диетический конфликт.

