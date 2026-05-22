import json
import tempfile
import unittest
from pathlib import Path

from src import evaluate


class EvaluateHelpersTest(unittest.TestCase):
    def test_load_jsonl_reads_rows_and_ignores_blank_lines(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "rows.jsonl"
            path.write_text(
                json.dumps({"id": "a"}, ensure_ascii=False)
                + "\n\n"
                + json.dumps({"id": "b"}, ensure_ascii=False)
                + "\n",
                encoding="utf-8",
            )

            self.assertEqual(evaluate.load_jsonl(path), [{"id": "a"}, {"id": "b"}])

    def test_get_score_accepts_int_and_string_scores(self) -> None:
        self.assertEqual(evaluate.get_score({"prediction": 42}, "prediction"), 42)
        self.assertEqual(evaluate.get_score({"score": "95"}, "score"), 95)
        self.assertEqual(evaluate.get_score({"final_score": "0"}, "final_score"), 0)

    def test_get_score_uses_first_valid_key(self) -> None:
        row = {"prediction": "bad", "score": 72}

        self.assertEqual(evaluate.get_score(row, "prediction", "score"), 72)

    def test_get_score_rejects_invalid_values(self) -> None:
        self.assertIsNone(evaluate.get_score({"prediction": -1}, "prediction"))
        self.assertIsNone(evaluate.get_score({"prediction": 101}, "prediction"))
        self.assertIsNone(evaluate.get_score({"prediction": "8.5"}, "prediction"))
        self.assertIsNone(evaluate.get_score({"prediction": None}, "prediction"))

    def test_reason_codes_returns_only_string_codes(self) -> None:
        row = {"reason_codes": ["good_match", 1, None, "wrong_intent"]}

        self.assertEqual(evaluate.reason_codes(row), {"good_match", "wrong_intent"})

    def test_reason_codes_rejects_non_list_input(self) -> None:
        self.assertEqual(evaluate.reason_codes({"reason_codes": "good_match"}), set())


if __name__ == "__main__":
    unittest.main()
