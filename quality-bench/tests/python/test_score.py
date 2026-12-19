"""Scoring audit regressions: MATH notation, embedded choices, accepted alternatives."""
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, HERE)

import score  # noqa: E402


class MathScoringTests(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(HERE, "questions", "questions_math.json")) as f:
            self.questions = {str(q["id"]): q for q in json.load(f)}

    def eq(self, tid, answer):
        return score.math_equal_answer(answer, [self._truth[tid]], self.questions[tid]["question"])

    @classmethod
    def setUpClass(cls):
        with open(os.path.join(HERE, "truth", "truth_math.json")) as f:
            cls._truth = {str(t["id"]): t["answer"] for t in json.load(f)}

    def test_infinity_spelling_and_unicode(self):
        for ans in ("[1, infinity)", "[1,infty)", "[1,∞)", "[1, infty)"):
            self.assertTrue(self.eq("142", ans), ans)

    def test_interval_union_variants(self):
        for ans in (
            "(-infinity, -2) U (-1, 0) U (1, infinity)",
            "(-\\infty,-2) \\cup (-1,0)\\cup (1, \\infty)",
            "(-∞, -2) ∪ (-1, 0) ∪ (1, ∞)",
            "(-oo,-2)U(-1,0)U(1,oo)",
            "(-infinity, -2) union (-1, 0) union (1, infinity)",
        ):
            self.assertTrue(self.eq("4219", ans), ans)
        self.assertFalse(self.eq("4219", "(-\\infty,-1)\\cup(-1,0)\\cup(1,\\infty)"))
        self.assertFalse(self.eq("4219", "(-1, 1)"))

    def test_embedded_multiple_choice_letters(self):
        self.assertTrue(self.eq("2182", "A"))
        self.assertFalse(self.eq("2182", "C"))
        self.assertTrue(self.eq("3091", "C"))
        self.assertFalse(self.eq("3091", "B"))

    def test_accepted_alternatives(self):
        truth = [{"id": "1", "answer": 3, "accept": [1]},
                 {"id": "2", "answer": "2", "accept": ["1"]}]
        self.assertEqual(score.score_mc({"1": 1, "2": "1"}, truth), (2, 2))

    def test_invalid_items_are_excluded(self):
        truth = [{"id": "1", "answer": 3},
                 {"id": "2", "answer": 1, "invalid": True}]
        self.assertEqual(score.score_mc({"1": 3, "2": 0}, truth), (1, 1))

    def test_humaneval_common_typing_imports(self):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            sol = os.path.join(td, "solutions.py")
            with open(sol, "w") as f:
                f.write("from typing import List\n\n"
                        "def keep_ints(values: List[Any]) -> List[int]:\n"
                        "    return [v for v in values if isinstance(v, int)]\n")
            truth = [{"id": "HumanEval/0", "entry_point": "keep_ints",
                      "test": "def check(candidate):\n"
                              "    assert candidate([1, 'x', 2]) == [1, 2]"}]
            res = score.score_humaneval(sol, truth)
            self.assertEqual(res, [("HumanEval/0", True, "")])


if __name__ == "__main__":
    unittest.main()
