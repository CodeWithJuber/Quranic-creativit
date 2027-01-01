"""Regression tests for the offline workflow. Run as a standalone script."""
from itertools import product
import json
from pathlib import Path
import unittest
from check import GATES, RULES, assess, check, unique


def row(kind="claim", support="demonstrated", **changes):
    return dict({"id": "test", "kind": kind, "support": support,
                 "basis": "Synthetic assessment for routing only", "review": "clear",
                 "gates": {g: "pass" for g in GATES}, "passes": []}, **changes)


def fail(gate, **extra):
    r = row(**extra)
    r["gates"][gate] = "fail"
    return r


class Routes(unittest.TestCase):
    def test_mixed_prompt(self):
        path = Path(__file__).resolve().parent.parent / "examples" / "library.json"
        result = assess(json.loads(path.read_text(encoding="utf8")))["results"]
        self.assertEqual([x["decision"] for x in result], ["draft", "hold", "test"])

    def test_proof(self):
        self.assertEqual(check(row())["output"], "O1")

    def test_report(self):
        self.assertEqual(check(row("report", "unverified"))["loop"], "L4")

    def test_hold_is_distinct_from_rejection(self):
        self.assertIsNone(check(row(support="unverified"))["output"])
        self.assertEqual(check(row(support="refuted"))["output"], "O5")

    def test_hypothesis(self):
        r = check(row(support="hypothesis"))
        self.assertEqual((r["disposition"], r["output"], r["loop"]), ("D_Z", "O2", "L9"))

    def test_symbol(self):
        self.assertEqual(check(row("parable", "symbolic"))["disposition"], "D_T")

    def test_practice(self):
        self.assertEqual(check(row("practice", "proposal"))["output"], "O4")

    def test_reflection(self):
        self.assertEqual(check(row("reflection", "personal"))["output"], "O6")

    def test_gate_1(self):
        self.assertEqual(check(fail("F1"))["decision"], "reject")

    def test_gate_2(self):
        self.assertEqual(check(fail("F2"))["loop"], "L7")

    def test_gate_3(self):
        self.assertEqual(check(fail("F3", kind="parable", support="symbolic"))["loop"], "L8")

    def test_gate_4(self):
        self.assertEqual(check(fail("F4"))["decision"], "quarantine")

    def test_repair(self):
        self.assertEqual(check(row(review="inference"))["loop"], "L5")
        self.assertEqual(check(row(review="conflict"))["loop"], "L6")
        self.assertEqual(check(row("artifact", "draft", review="design"))["loop"], "L2")

    def test_unknown(self):
        self.assertEqual(check(row(review="unknown"))["decision"], "hold")

    def test_three_unchanged(self):
        for n in range(6):
            r = check(row(passes=["repeat"]*n))
            self.assertEqual(r["decision"] == "pause", n >= 3)

    def test_progress_resets_only_current_pass(self):
        for x in ("evidence", "structure", "perspective"):
            r = check(row(passes=["repeat"]*3+[x, "repeat"]))
            self.assertEqual(r["unchanged"], 1)

    def test_halt_never_overrules_harm(self):
        self.assertEqual(check(fail("F4", passes=["repeat"]*3))["output"], "O5")

    def test_all_gate_combinations(self):
        for kind in RULES:
            for support in RULES[kind]:
                for values in product(("pass", "fail", "open"), repeat=4):
                    r = check(row(kind, support, gates=dict(zip(GATES, values))))
                    if any(x != "pass" for x in values):
                        self.assertIn(r["output"], (None, "O5"))
                    if "fail" in (values[0], values[3]):
                        self.assertEqual(r["output"], "O5")

    def test_invalid_combinations(self):
        for r in (row("parable", "demonstrated"), row("report", "hypothesis"),
                  row(review="design"), row(gates={}), row(passes=[False]),
                  row(basis=" "), row(extra="ignored"), row(gates=dict.fromkeys(GATES,"yes"))):
            with self.assertRaises(ValueError):
                check(r)

    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError):
            assess([row(),row()])
        with self.assertRaises(ValueError):
            json.loads('{"F1":"fail","F1":"pass"}', object_pairs_hook=unique)


if __name__ == "__main__":
    unittest.main(verbosity=2)
