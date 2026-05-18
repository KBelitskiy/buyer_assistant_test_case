"""
Минимальный авто-судья качества ответов покупательского ассистента.

Текущее качество низкое. Задача — разобраться почему и улучшить.
"""

import json
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "real_sample.jsonl"
OUTPUT_PATH = ROOT / "outputs" / "predictions.jsonl"

MODEL = "gpt-4o-mini"

client = OpenAI(
    api_key=os.environ["OPENAI_API_KEY"],
    base_url=os.environ.get("OPENAI_BASE_URL"),
)


PROMPT = """Оцени ответ ассистента.
Поставь 1, если ответ подходит пользователю.
Поставь -1, если ответ не подходит.

Вопрос: {question}
Ответ: {answer}

Верни только одно число: 1 или -1.
"""


def load_data(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def judge(question: str, answer: str) -> int:
    prompt = PROMPT.format(question=question, answer=answer)
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
    )
    raw = response.choices[0].message.content.strip()
    first_token = raw.split()[0] if raw else ""
    if first_token == "-1":
        return -1
    if first_token == "1":
        return 1
    return 1


def main() -> None:
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    rows = load_data(DATA_PATH)
    total = len(rows)
    print(f"Загружено {total} примеров", flush=True)

    with OUTPUT_PATH.open("w", encoding="utf-8") as f:
        for i, row in enumerate(rows, 1):
            print(f"Прогон кейса {i}/{total}: {row['id']}", flush=True)
            prediction = judge(row["question"], row["answer"])
            f.write(json.dumps({"id": row["id"], "prediction": prediction}, ensure_ascii=False) + "\n")
            print(f"  обработано {i}/{total}, prediction={prediction}", flush=True)

    print(f"Готово. Результаты: {OUTPUT_PATH}", flush=True)


if __name__ == "__main__":
    main()
