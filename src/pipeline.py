"""
Минимальный авто-судья качества ответов покупательского ассистента.

Текущее качество низкое. Задача — разобраться почему и улучшить.
"""

import argparse
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "labeled_cases.jsonl"
OUTPUT_PATH = ROOT / "outputs" / "predictions.jsonl"

MODEL = "gpt-4o-mini"

client = OpenAI(
    api_key=os.environ["OPENAI_API_KEY"],
    base_url=os.environ.get("OPENAI_BASE_URL"),
)


PROMPT = """Оцени ответ ассистента.
Можно поставить число от 0 до 100, а можно коротко написать словами:
плохой, средний, хороший, отлично.
Если сомневаешься, поясни мысль в одном предложении.

Вопрос: {question}
Ответ: {answer}

Ответь кратко.
"""


def load_data(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def judge(question: str, answer: str) -> int:
    # Базовый судья намеренно не смотрит на products и не возвращает причины.
    # Это стартовая точка для анализа, а не ожидаемое финальное решение.
    prompt = PROMPT.format(question=question, answer=answer)
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
    )
    raw = response.choices[0].message.content.strip()
    try:
        value = int(raw)
    except ValueError:
        return 0
    return max(0, min(100, value))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run baseline LLM judge.")
    parser.add_argument("--input", type=Path, default=DATA_PATH, help="Path to labeled jsonl data.")
    parser.add_argument("--output", type=Path, default=OUTPUT_PATH, help="Path to predictions jsonl.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output_path = args.output
    output_path.parent.mkdir(parents=True, exist_ok=True)
    rows = load_data(args.input)
    total = len(rows)
    print(f"Загружено {total} примеров", flush=True)

    with output_path.open("w", encoding="utf-8") as f:
        for i, row in enumerate(rows, 1):
            print(f"Прогон кейса {i}/{total}: {row['id']}", flush=True)
            prediction = judge(row["question"], row["answer"])
            f.write(json.dumps({"id": row["id"], "prediction": prediction}, ensure_ascii=False) + "\n")
            print(f"  обработано {i}/{total}, prediction={prediction}", flush=True)

    print(f"Готово. Результаты: {output_path}", flush=True)


if __name__ == "__main__":
    main()
