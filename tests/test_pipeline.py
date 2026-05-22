import unittest
from types import SimpleNamespace
import tempfile
import json
from pathlib import Path

from src import pipeline


def fake_response(content: str) -> SimpleNamespace:
    return SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(
                    content=content,
                )
            )
        ]
    )


class FakeCompletions:
    def __init__(self, contents: list[str]) -> None:
        self.contents = contents
        self.calls: list[dict] = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        if not self.contents:
            raise AssertionError("No fake responses left")
        return fake_response(self.contents.pop(0))


class FakeClient:
    def __init__(self, contents: list[str]) -> None:
        self.completions = FakeCompletions(contents)
        self.chat = SimpleNamespace(completions=self.completions)


class PipelineHelpersTest(unittest.TestCase):
    def test_build_messages_includes_full_context(self) -> None:
        messages = pipeline.build_messages(
            "question text",
            "answer text",
            [{"title": "Milk", "price": 99, "weight": "1 l"}],
        )

        self.assertEqual(len(messages), 1)
        self.assertEqual(messages[0]["role"], "user")
        self.assertIn("question text", messages[0]["content"])
        self.assertIn("answer text", messages[0]["content"])
        self.assertIn("Milk", messages[0]["content"])
        self.assertIn('"price": 99', messages[0]["content"])
        self.assertIn('"weight": "1 l"', messages[0]["content"])
        self.assertIn("JSON", messages[0]["content"])
        self.assertIn("Не считай противоречием", messages[0]["content"])
        self.assertIn("exact_query_polluted", messages[0]["content"])
        self.assertIn("score 35 или ниже", messages[0]["content"])
        self.assertIn("широкого категорийного запроса", messages[0]["content"])
        self.assertIn("найди явную фразу в answer", messages[0]["content"])
        self.assertIn("проблема видна только из products", messages[0]["content"])
        self.assertIn("Бюджет, возраст, запрет", messages[0]["content"])
        self.assertIn("Не применяй его к бюджету", messages[0]["content"])
        self.assertIn("моцарелла не являются ошибкой", messages[0]["content"])
        self.assertIn("answer не упомянул", messages[0]["content"])
        self.assertIn("те же плохие товары", messages[0]["content"])
        self.assertIn("для дошкольника", messages[0]["content"])
        for score in pipeline.SCORE_ANCHORS:
            self.assertIn(str(score), messages[0]["content"])
        for reason_code in pipeline.ALLOWED_REASON_CODES:
            self.assertIn(reason_code, messages[0]["content"])

    def test_build_case_payload_omits_golden_fields(self) -> None:
        payload = pipeline.build_case_payload(
            {
                "id": "case_1",
                "question": "q",
                "answer": "a",
                "products": [{"id": "p1", "title": "Milk", "price": 99, "weight": "1 l"}],
                "label": 95,
                "reason_codes": ["good_match"],
                "gold_explanation": "gold",
            }
        )

        self.assertEqual(payload["question"], "q")
        self.assertEqual(payload["answer"], "a")
        self.assertEqual(payload["products"], [{"title": "Milk", "price": 99, "weight": "1 l"}])
        self.assertNotIn("label", payload)
        self.assertNotIn("reason_codes", payload)
        self.assertNotIn("gold_explanation", payload)
        self.assertNotIn("id", payload["products"][0])

    def test_normalize_products_preserves_numeric_prices(self) -> None:
        products = pipeline.normalize_products(
            [{"title": "Dinner", "price": 259, "weight": "500 g", "label": 0}]
        )

        self.assertEqual(products, [{"title": "Dinner", "price": 259, "weight": "500 g"}])

    def test_parse_integer_prediction_preserves_baseline_behavior(self) -> None:
        self.assertEqual(pipeline.parse_integer_prediction("42"), 42)
        self.assertEqual(pipeline.parse_integer_prediction("-5"), 0)
        self.assertEqual(pipeline.parse_integer_prediction("120"), 100)
        self.assertEqual(pipeline.parse_integer_prediction("хорошо"), 0)

    def test_validate_structured_prediction_accepts_valid_payload(self) -> None:
        payload = {
            "prediction": 95,
            "reason_codes": ["good_match"],
            "evidence": ["Товары соответствуют запросу."],
        }

        self.assertEqual(pipeline.validate_structured_prediction(payload), payload)

    def test_validate_structured_prediction_rejects_bad_prediction(self) -> None:
        with self.assertRaises(ValueError):
            pipeline.validate_structured_prediction(
                {"prediction": 101, "reason_codes": ["good_match"], "evidence": []}
            )

        with self.assertRaises(ValueError):
            pipeline.validate_structured_prediction(
                {"prediction": "95", "reason_codes": ["good_match"], "evidence": []}
            )

        with self.assertRaises(ValueError):
            pipeline.validate_structured_prediction(
                {"prediction": 70, "reason_codes": ["good_match"], "evidence": []}
            )

    def test_validate_structured_prediction_rejects_bad_reason_codes(self) -> None:
        with self.assertRaises(ValueError):
            pipeline.validate_structured_prediction(
                {"prediction": 95, "reason_codes": ["unknown"], "evidence": []}
            )

        with self.assertRaises(ValueError):
            pipeline.validate_structured_prediction(
                {"prediction": 95, "reason_codes": "good_match", "evidence": []}
            )

        with self.assertRaises(ValueError):
            pipeline.validate_structured_prediction(
                {"prediction": 95, "reason_codes": [], "evidence": []}
            )

        with self.assertRaises(ValueError):
            pipeline.validate_structured_prediction(
                {
                    "prediction": 95,
                    "reason_codes": [
                        "good_match",
                        "partial_but_useful",
                        "low_coverage",
                        "wrong_intent",
                    ],
                    "evidence": [],
                }
            )

    def test_validate_structured_prediction_rejects_bad_evidence(self) -> None:
        with self.assertRaises(ValueError):
            pipeline.validate_structured_prediction(
                {"prediction": 95, "reason_codes": ["good_match"], "evidence": [1]}
            )

        with self.assertRaises(ValueError):
            pipeline.validate_structured_prediction(
                {"prediction": 95, "reason_codes": ["good_match"], "evidence": "ok"}
            )

    def test_parse_structured_prediction_accepts_valid_json(self) -> None:
        raw = json.dumps(
            {
                "prediction": 82,
                "reason_codes": ["partial_but_useful"],
                "evidence": ["Ответ частично полезен."],
            },
            ensure_ascii=False,
        )

        self.assertEqual(
            pipeline.parse_structured_prediction(raw),
            {
                "prediction": 82,
                "reason_codes": ["partial_but_useful"],
                "evidence": ["Ответ частично полезен."],
            },
        )

    def test_parse_structured_prediction_rejects_invalid_json(self) -> None:
        with self.assertRaises(ValueError):
            pipeline.parse_structured_prediction("not-json")

    def test_judge_retries_invalid_json(self) -> None:
        client = FakeClient(
            [
                "not-json",
                json.dumps(
                    {
                        "prediction": 95,
                        "reason_codes": ["good_match"],
                        "evidence": ["ok"],
                    }
                ),
            ]
        )

        result = pipeline.judge("q", "a", client=client, max_retries=1)

        self.assertEqual(result["prediction"], 95)
        self.assertEqual(len(client.completions.calls), 2)

    def test_judge_raises_after_invalid_json_retries(self) -> None:
        client = FakeClient(["not-json", "still-not-json"])

        with self.assertRaises(RuntimeError):
            pipeline.judge("q", "a", client=client, max_retries=1)

    def test_judge_uses_temperature_zero_and_response_format(self) -> None:
        client = FakeClient(
            [
                json.dumps(
                    {
                        "prediction": 95,
                        "reason_codes": ["good_match"],
                        "evidence": [],
                    }
                )
            ]
        )

        pipeline.judge("q", "a", client=client, max_retries=0)

        call = client.completions.calls[0]
        self.assertEqual(call["temperature"], 0)
        self.assertEqual(call["response_format"]["type"], "json_schema")

    def test_write_predictions_writes_one_row_per_input(self) -> None:
        client = FakeClient(
            [
                json.dumps({"prediction": 95, "reason_codes": ["good_match"], "evidence": ["ok"]}),
                json.dumps({"prediction": 10, "reason_codes": ["wrong_intent"], "evidence": ["bad"]}),
            ]
        )
        rows = [
            {"id": "case_1", "question": "q1", "answer": "a1", "products": []},
            {"id": "case_2", "question": "q2", "answer": "a2", "products": []},
        ]

        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "predictions.jsonl"
            written = pipeline.write_predictions(rows, output_path, client=client)
            output_rows = [
                json.loads(line)
                for line in output_path.read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]

        self.assertEqual(written, 2)
        self.assertEqual(len(output_rows), 2)
        self.assertEqual(output_rows[0]["id"], "case_1")
        self.assertEqual(output_rows[0]["prediction"], 95)
        self.assertEqual(output_rows[0]["reason_codes"], ["good_match"])

    def test_write_predictions_respects_limit(self) -> None:
        client = FakeClient(
            [
                json.dumps({"prediction": 95, "reason_codes": ["good_match"], "evidence": ["ok"]}),
            ]
        )
        rows = [
            {"id": "case_1", "question": "q1", "answer": "a1", "products": []},
            {"id": "case_2", "question": "q2", "answer": "a2", "products": []},
        ]

        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "custom.jsonl"
            written = pipeline.write_predictions(rows, output_path, client=client, limit=1)
            output_rows = [
                json.loads(line)
                for line in output_path.read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]

        self.assertEqual(written, 1)
        self.assertEqual(len(output_rows), 1)
        self.assertEqual(output_rows[0]["id"], "case_1")

    def test_parse_ids_accepts_comma_separated_ids(self) -> None:
        self.assertEqual(pipeline.parse_ids("case_001, case_003,,case_005"), {"case_001", "case_003", "case_005"})
        self.assertIsNone(pipeline.parse_ids(""))
        self.assertIsNone(pipeline.parse_ids(None))

    def test_select_rows_filters_by_ids_and_limit(self) -> None:
        rows = [
            {"id": "case_001"},
            {"id": "case_002"},
            {"id": "case_003"},
            {"id": "case_004"},
        ]

        self.assertEqual(
            pipeline.select_rows(rows, ids={"case_001", "case_003"}),
            [{"id": "case_001"}, {"id": "case_003"}],
        )
        self.assertEqual(
            pipeline.select_rows(rows, ids={"case_001", "case_003", "case_004"}, limit=2),
            [{"id": "case_001"}, {"id": "case_003"}],
        )

    def test_write_predictions_filters_by_ids(self) -> None:
        client = FakeClient(
            [
                json.dumps({"prediction": 95, "reason_codes": ["good_match"], "evidence": ["ok"]}),
            ]
        )
        rows = [
            {"id": "case_1", "question": "q1", "answer": "a1", "products": []},
            {"id": "case_2", "question": "q2", "answer": "a2", "products": []},
        ]

        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "custom.jsonl"
            written = pipeline.write_predictions(rows, output_path, client=client, ids={"case_2"})
            output_rows = [
                json.loads(line)
                for line in output_path.read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]

        self.assertEqual(written, 1)
        self.assertEqual(len(output_rows), 1)
        self.assertEqual(output_rows[0]["id"], "case_2")


if __name__ == "__main__":
    unittest.main()
