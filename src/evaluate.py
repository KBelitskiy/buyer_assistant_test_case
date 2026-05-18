"""
Расчёт метрики согласованности с голден-разметкой.
"""

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "real_sample.jsonl"
PRED_PATH = ROOT / "outputs" / "predictions.jsonl"


def load_jsonl(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def safe_div(numerator: float, denominator: float) -> float:
    return numerator / denominator if denominator else 0.0


def f1(precision: float, recall: float) -> float:
    return safe_div(2 * precision * recall, precision + recall)


def main() -> None:
    data = load_jsonl(DATA_PATH)
    preds = {row["id"]: row["prediction"] for row in load_jsonl(PRED_PATH)}

    golden = [(row["id"], row["label"]) for row in data if row["label"] is not None]
    print(f"Голден: {len(golden)} примеров. Предикты: {len(preds)}.")

    matched = [(label, preds[id_]) for id_, label in golden if id_ in preds]
    if not matched:
        print("Нет пересечения голдена и предиктов.")
        return

    correct = sum(1 for label, pred in matched if label == pred)
    accuracy = correct / len(matched)

    labels = [-1, 1]
    confusion = Counter((label, pred) for label, pred in matched)
    total = len(matched)

    print()
    print("Confusion matrix (rows = golden, columns = prediction)")
    print("           pred -1   pred  1")
    for label in labels:
        print(
            f"gold {label:>2}   "
            f"{confusion[(label, -1)]:>7}   "
            f"{confusion[(label, 1)]:>7}"
        )

    print()
    print("Metrics")
    print(f"accuracy = {accuracy:.3f}  ({correct}/{total})")
    print(f"baseline always 1 accuracy = {sum(1 for label, _ in matched if label == 1) / total:.3f}")

    per_class: dict[int, dict[str, float]] = {}
    for label in labels:
        tp = confusion[(label, label)]
        fp = sum(confusion[(other, label)] for other in labels if other != label)
        fn = sum(confusion[(label, other)] for other in labels if other != label)
        support = sum(confusion[(label, pred)] for pred in labels)
        precision = safe_div(tp, tp + fp)
        recall = safe_div(tp, tp + fn)
        per_class[label] = {
            "precision": precision,
            "recall": recall,
            "f1": f1(precision, recall),
            "support": support,
        }
        print(
            f"class {label:>2}: "
            f"precision={precision:.3f}, "
            f"recall={recall:.3f}, "
            f"f1={per_class[label]['f1']:.3f}, "
            f"support={support}"
        )

    macro_f1 = sum(per_class[label]["f1"] for label in labels) / len(labels)
    weighted_f1 = sum(per_class[label]["f1"] * per_class[label]["support"] for label in labels) / total
    balanced_accuracy = sum(per_class[label]["recall"] for label in labels) / len(labels)

    tp_bad = confusion[(-1, -1)]
    fp_bad = confusion[(1, -1)]
    fn_bad = confusion[(-1, 1)]
    tn_bad = confusion[(1, 1)]
    false_negative_rate_bad = safe_div(fn_bad, fn_bad + tp_bad)
    false_positive_rate_bad = safe_div(fp_bad, fp_bad + tn_bad)

    print()
    print(f"macro f1 = {macro_f1:.3f}")
    print(f"weighted f1 = {weighted_f1:.3f}")
    print(f"balanced accuracy = {balanced_accuracy:.3f}")
    print(f"false negative rate for -1 = {false_negative_rate_bad:.3f}")
    print(f"false positive rate for -1 = {false_positive_rate_bad:.3f}")


if __name__ == "__main__":
    main()
