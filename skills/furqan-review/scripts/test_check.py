"""Regression tests for the offline workflow. Run as a standalone script."""
from itertools import product
import json
from pathlib import Path
import unittest
from check import GATES, RULES, assess, check, unique


def row(kind="claim", support="demonstrated", **changes):
    r = {"id": "test", "kind": kind, "support": support,
         "basis": "Synthetic assessment for routing only", "review": "clear",
         "gates": {g: "pass" for g in GATES}, "passes": []}
    if support == "demonstrated":
        r["proof"] = "record"
    return dict(r, **changes)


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

    def test_precedence_of_every_combination(self):
        """Compare the router with references/routes.md, written again as an ordered table."""
        def table(kind, support, gates, review, halted):
            fails = {g for g in GATES if gates[g] == "fail"}
            return next(result for applies, result in (
                ("F1" in fails, ("reject", "F1", "O5", None)),
                ("F4" in fails, ("quarantine", "F4", "O5", None)),
                (support == "refuted", ("reject", "refuted", "O5", None)),
                (halted, ("pause", "HALT", None, None)),
                (support == "unverified", ("hold", "W1", None, "L4")),
                ("F2" in fails, ("revise", "F2", None, "L7")),
                ("F3" in fails, ("reinterpret", "F3", None, "L8")),
                ("open" in gates.values(),
                 ("hold", next((g for g in GATES if gates[g] == "open"), None), None, None)),
                (review == "unknown", ("hold", "incomplete review", None, "L4")),
                (review == "design", ("revise", "design", None, "L2")),
                (review == "inference", ("revise", "inference", None, "L5")),
                (review == "conflict", ("revise", "conflict", None, "L6")),
                (support == "demonstrated", ("bounded result", "given record", "O1", None)),
                (support == "hypothesis", ("test", "limited evidence", "O2", "L9")),
                (kind == "practice", ("propose", "practice", "O4", "L9")),
                (kind == "reflection", ("personal only", "self-report", "O6", None)),
                (True, ("draft", kind, "O3", "L9")),
            ) if applies)
        count = 0
        for kind, support in [(k, s) for k in RULES for s in RULES[k]]:
            reviews = ["clear", "inference", "conflict", "unknown"]
            reviews += ["design"] if kind in ("artifact", "parable", "practice") else []
            for values in product(("pass", "fail", "open"), repeat=4):
                for review, repeats in product(reviews, (0, 2, 3)):
                    gates = dict(zip(GATES, values))
                    r = check(row(kind, support, gates=gates, review=review,
                                  passes=["repeat"] * repeats))
                    with self.subTest(kind=kind, support=support, gates=gates, review=review,
                                      repeats=repeats):
                        self.assertEqual((r["decision"], r["reason"], r["output"], r["loop"]),
                                         table(kind, support, gates, review, repeats >= 3))
                    count += 1
        self.assertEqual(count, 81 * 3 * (11 * 4 + 3))

    def test_certainty_needs_a_named_proof(self):
        for proof in ("inner certainty", "", None, 1):
            with self.assertRaises(ValueError):
                check(row(proof=proof))
        unnamed = row()
        del unnamed["proof"]
        with self.assertRaises(ValueError):
            check(unnamed)
        with self.assertRaises(ValueError):
            check(row(support="hypothesis", proof="record"))

    def test_basis_must_say_something(self):
        for basis in ("yes", "trust me", "it is verified", " "):
            with self.assertRaises(ValueError):
                check(row(basis=basis))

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
