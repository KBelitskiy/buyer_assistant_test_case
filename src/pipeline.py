"""
Минимальный авто-судья качества ответов покупательского ассистента.

Текущее качество низкое. Задача — разобраться почему и улучшить.
"""

import argparse
import json
import os
from pathlib import Path
from typing import Any, Optional

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "labeled_cases.jsonl"
OUTPUT_PATH = ROOT / "outputs" / "predictions.jsonl"

MODEL = "gpt-4o-mini"
MAX_RETRIES = 2
SCORE_ANCHORS = (0, 8, 10, 15, 18, 20, 25, 35, 72, 82, 95)
ALLOWED_REASON_CODES = {
    "good_match",
    "partial_but_useful",
    "violates_hard_constraint",
    "wrong_intent",
    "low_coverage",
    "irrelevant_products",
    "products_contradict_answer",
    "unsafe_or_diet_risk",
    "duplicates_or_noise",
    "exact_query_polluted",
}

_client: Optional[Any] = None


PROMPT = """Оцени ответ ассистента.
Фактическая рекомендация ассистента — это список товаров. Текст ответа используй как вторичный источник: он может объяснять намерение, но если текст и товары расходятся, оценивай по товарам.

Порядок решения:
1. Сформулируй намерение пользователя и явные ограничения: без/не/только, возраст, бюджет, диета, аллергия, религия, точный формат товара.
2. Проверь товары: подходят ли они запросу, нарушают ли запреты, хватает ли покрытия, нет ли подмены сценария или загрязнения списка.
3. Сравни текст ответа с товарами: если текст явно обещает свойство, которое товары нарушают, это отдельная причина. Не считай противоречием то, что текст короткий, общий или не перечисляет все товары.
4. Выбери главный reason_code, затем при необходимости 1-2 дополнительных.
5. Выбери prediction только из score anchors.

Строгость:
- Детские, аллергические, медицинские, религиозные, диетические запросы, явные запреты и точные товарные запросы оценивай строго.
- Один явно запрещенный или рискованный товар может сильно снизить оценку.
- Хороший текст не компенсирует плохие товары.
- Короткий или неидеальный текст не снижает оценку, если товары точные и полезные.
- Если товары покрывают запрос, не штрафуй за то, что answer не упомянул каждый товар.
- Для широкого категорийного запроса ставь good_match и высокий score, если товары релевантны категории и ограничения соблюдены. Не требуй полноты всей категории.
- Для точного товарного запроса похожие, но неверные товары сильно загрязняют выдачу. Если один правильный товар соседствует с несколькими похожими неверными, обычно выбирай exact_query_polluted и score 35 или ниже.
- Бюджет, возраст, запрет, аллергия, диета и религия — это hard constraints. Если они нарушены, предпочитай violates_hard_constraint или unsafe_or_diet_risk, а не exact_query_polluted.
- exact_query_polluted применяй только к точному товарному запросу или узкой товарной категории. Не применяй его к бюджету, возрасту, аллергии, диете или сценарным запросам.
- Если запрос про ингредиенты или продукты для блюда, а товары являются готовым блюдом или другим сценарием, предпочитай wrong_intent, а не exact_query_polluted.
- Если товары для более младшего возраста безопасны, но плохо подходят более старшему ребенку или слишком узко закрывают запрос, это partial_but_useful, а не идеальный good_match.
- "Не плавленые сыры" означает исключить плавленый сыр; мягкий сыр или моцарелла не являются ошибкой сами по себе.
- Если answer просто перечисляет те же плохие товары, это не products_contradict_answer. Противоречие есть только когда answer утверждает, что ограничение соблюдено, а products показывают нарушение.
- Детские продукты с маркировкой для более младшего возраста могут быть безопасны для дошкольника, но обычно не идеальны для такого запроса: выбирай partial_but_useful и 72 или 82, если других проблем нет.

Score anchors:
{score_anchors}

Ориентиры score anchors:
- 95: задача решена, ограничения соблюдены, сильных проблем нет.
- 82: ответ полезен, но заметно неполон или неидеален.
- 72: ответ полезен, но требует доработки пользователем.
- 35: есть полезные элементы, но точный запрос или сценарий существенно испорчен.
- 25, 20, 18: подмена сценария или очень слабое покрытие при небольшой связи с запросом.
- 15, 10, 8: почти все плохо, но есть минимальная связь; ниже при запретах, рисках и противоречиях.
- 0: рекомендация неприемлема, связь с запросом отсутствует или нарушен критичный риск.

Различай похожие причины:
- violates_hard_constraint: нарушен явный запрет, бюджет, возраст или жесткое условие.
- unsafe_or_diet_risk: риск для детского, диетического, медицинского, аллергического или религиозного запроса.
- exact_query_polluted: точный товарный запрос разбавлен похожими, но неверными товарами.
- irrelevant_products: много товаров не из задачи, не обязательно точный запрос.
- wrong_intent: ассистент решает другой сценарий.
- low_coverage: сценарий понят, но найдено слишком мало.
- products_contradict_answer: только если текст явно обещает свойство или соблюдение ограничения, а товары это нарушают. Не ставь этот код из-за короткого, неполного или общего текста.

Правила выбора кода:
- Если ответ хороший, не ставь good_match вместе с сильными отрицательными кодами.
- Если товары хорошие, а текст неполный, это не products_contradict_answer.
- Перед тем как ставить products_contradict_answer, найди явную фразу в answer, которую нарушают товары. Если такой фразы нет, не ставь этот код.
- Если проблема видна только из products, но answer ничего явно не обещает, используй другой код: violates_hard_constraint, unsafe_or_diet_risk, exact_query_polluted, wrong_intent, low_coverage или irrelevant_products.
- Запрещено ставить products_contradict_answer только потому, что answer не упомянул товар из question.
- Запрещено ставить products_contradict_answer, если evidence формулируется как "answer не упомянул" или "answer неполный".
- Запрещено ставить products_contradict_answer, если answer и products согласованно описывают один и тот же плохой набор; в этом случае выбирай главный код фактической ошибки.
- Если точный запрос загрязнен похожими неверными товарами, предпочти exact_query_polluted перед irrelevant_products.
- Если ассистент решает другой сценарий, предпочти wrong_intent перед low_coverage.

Верни только JSON с полями:
- prediction: одно число из score anchors;
- reason_codes: список из 1-3 кодов причин из допустимого списка, первый код главный;
- evidence: список коротких фактических доказательств.

Допустимые reason_codes:
{reason_codes}

Вопрос: {question}
Ответ: {answer}
Товары:
{products}
"""

JUDGE_RESPONSE_SCHEMA = {
    "name": "judge_prediction",
    "strict": True,
    "schema": {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "prediction": {
                "type": "integer",
                "enum": list(SCORE_ANCHORS),
            },
            "reason_codes": {
                "type": "array",
                "minItems": 1,
                "maxItems": 3,
                "items": {
                    "type": "string",
                    "enum": sorted(ALLOWED_REASON_CODES),
                },
            },
            "evidence": {
                "type": "array",
                "items": {"type": "string"},
            },
        },
        "required": ["prediction", "reason_codes", "evidence"],
    },
}


def load_data(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def load_environment() -> None:
    try:
        from dotenv import load_dotenv
    except ModuleNotFoundError:
        return
    load_dotenv()


def get_client() -> Any:
    global _client
    if _client is None:
        load_environment()
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is required to run the judge pipeline.")
        from openai import OpenAI

        _client = OpenAI(
            api_key=api_key,
            base_url=os.environ.get("OPENAI_BASE_URL"),
        )
    return _client


def normalize_products(products: Any) -> list[dict[str, Any]]:
    if not isinstance(products, list):
        return []

    normalized = []
    for product in products:
        if not isinstance(product, dict):
            continue
        normalized.append(
            {
                "title": product.get("title"),
                "price": product.get("price"),
                "weight": product.get("weight"),
            }
        )
    return normalized


def build_case_payload(row: dict[str, Any]) -> dict[str, Any]:
    return {
        "question": row["question"],
        "answer": row["answer"],
        "products": normalize_products(row.get("products", [])),
    }


def build_messages(question: str, answer: str, products: Optional[list[dict[str, Any]]] = None) -> list[dict[str, str]]:
    prompt = PROMPT.format(
        question=question,
        answer=answer,
        products=json.dumps(normalize_products(products or []), ensure_ascii=False, indent=2),
        score_anchors=", ".join(str(score) for score in SCORE_ANCHORS),
        reason_codes=", ".join(sorted(ALLOWED_REASON_CODES)),
    )
    return [{"role": "user", "content": prompt}]


def json_schema_response_format() -> dict[str, Any]:
    return {
        "type": "json_schema",
        "json_schema": JUDGE_RESPONSE_SCHEMA,
    }


def json_object_response_format() -> dict[str, str]:
    return {"type": "json_object"}


def parse_integer_prediction(raw: str) -> int:
    try:
        value = int(raw.strip())
    except ValueError:
        return 0
    return max(0, min(100, value))


def valid_reason_codes(reason_codes: Any) -> bool:
    if not isinstance(reason_codes, list):
        return False
    return all(isinstance(code, str) and code in ALLOWED_REASON_CODES for code in reason_codes)


def valid_evidence(evidence: Any) -> bool:
    if not isinstance(evidence, list):
        return False
    return all(isinstance(item, str) for item in evidence)


def validate_structured_prediction(payload: dict[str, Any]) -> dict[str, Any]:
    prediction = payload.get("prediction")
    reason_codes = payload.get("reason_codes")
    evidence = payload.get("evidence")

    if not isinstance(prediction, int) or prediction not in SCORE_ANCHORS:
        raise ValueError("prediction must be one of the allowed score anchors")
    if not valid_reason_codes(reason_codes):
        raise ValueError("reason_codes must be a list of known reason code strings")
    if not 1 <= len(reason_codes) <= 3:
        raise ValueError("reason_codes must contain from 1 to 3 codes")
    if not valid_evidence(evidence):
        raise ValueError("evidence must be a list of strings")

    return {
        "prediction": prediction,
        "reason_codes": reason_codes,
        "evidence": evidence,
    }


def parse_structured_prediction(raw: str) -> dict[str, Any]:
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError("model response is not valid JSON") from exc
    if not isinstance(payload, dict):
        raise ValueError("model response must be a JSON object")
    return validate_structured_prediction(payload)


def schema_mode_not_supported(error: Exception) -> bool:
    message = str(error).lower()
    if "json_schema" not in message and "response_format" not in message:
        return False
    unsupported_markers = [
        "not support",
        "unsupported",
        "invalid parameter",
        "invalid response_format",
    ]
    return any(marker in message for marker in unsupported_markers)


def create_completion(client: Any, messages: list[dict[str, str]], response_format: dict[str, Any]) -> Any:
    return client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=0,
        response_format=response_format,
    )


def request_structured_completion(client: Any, messages: list[dict[str, str]]) -> Any:
    try:
        return create_completion(client, messages, json_schema_response_format())
    except Exception as exc:
        if not schema_mode_not_supported(exc):
            raise
    return create_completion(client, messages, json_object_response_format())


def response_content(response: Any) -> str:
    content = response.choices[0].message.content
    if not isinstance(content, str) or not content.strip():
        raise ValueError("model response content is empty")
    return content.strip()


def judge(
    question: str,
    answer: str,
    products: Optional[list[dict[str, Any]]] = None,
    client: Optional[Any] = None,
    max_retries: int = MAX_RETRIES,
) -> dict[str, Any]:
    # Вердикт остается на стороне LLM; Python только готовит контекст и валидирует JSON.
    active_client = client or get_client()
    messages = build_messages(question, answer, products)
    last_error: Optional[Exception] = None

    for _ in range(max_retries + 1):
        response = request_structured_completion(active_client, messages)
        try:
            return parse_structured_prediction(response_content(response))
        except ValueError as exc:
            last_error = exc

    raise RuntimeError("Model returned invalid structured prediction after retries.") from last_error


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run baseline LLM judge.")
    parser.add_argument("--input", type=Path, default=DATA_PATH, help="Path to labeled jsonl data.")
    parser.add_argument("--output", type=Path, default=OUTPUT_PATH, help="Path to predictions jsonl.")
    parser.add_argument("--limit", type=int, default=None, help="Process only the first N rows.")
    parser.add_argument(
        "--ids",
        type=str,
        default=None,
        help="Comma-separated case ids to process, for example: case_001,case_002.",
    )
    return parser.parse_args()


def parse_ids(raw_ids: Optional[str]) -> Optional[set[str]]:
    if raw_ids is None:
        return None
    ids = {item.strip() for item in raw_ids.split(",") if item.strip()}
    return ids or None


def select_rows(rows: list[dict[str, Any]], limit: Optional[int] = None, ids: Optional[set[str]] = None) -> list[dict[str, Any]]:
    selected_rows = rows
    if ids is not None:
        selected_rows = [row for row in selected_rows if row.get("id") in ids]
    if limit is not None:
        selected_rows = selected_rows[:limit]
    return selected_rows


def write_predictions(
    rows: list[dict[str, Any]],
    output_path: Path,
    client: Optional[Any] = None,
    limit: Optional[int] = None,
    ids: Optional[set[str]] = None,
) -> int:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    selected_rows = select_rows(rows, limit=limit, ids=ids)

    with output_path.open("w", encoding="utf-8") as f:
        for row in selected_rows:
            payload = build_case_payload(row)
            prediction = judge(
                payload["question"],
                payload["answer"],
                payload["products"],
                client=client,
            )
            output_row = {"id": row["id"], **prediction}
            f.write(json.dumps(output_row, ensure_ascii=False) + "\n")

    return len(selected_rows)


def main() -> None:
    args = parse_args()
    rows = load_data(args.input)
    rows_to_process = select_rows(rows, limit=args.limit, ids=parse_ids(args.ids))
    total = len(rows_to_process)
    print(f"Загружено {total} примеров", flush=True)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8") as f:
        for i, row in enumerate(rows_to_process, 1):
            print(f"Прогон кейса {i}/{total}: {row['id']}", flush=True)
            payload = build_case_payload(row)
            prediction = judge(payload["question"], payload["answer"], payload["products"])
            output_row = {"id": row["id"], **prediction}
            f.write(json.dumps(output_row, ensure_ascii=False) + "\n")
            print(f"  обработано {i}/{total}, prediction={prediction['prediction']}", flush=True)

    print(f"Готово. Результаты: {args.output}", flush=True)


if __name__ == "__main__":
    main()
