"""Offline regression tests for the synthetic teaching demonstration."""
import subprocess
import sys
import unittest
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))
import signed_switch as sw  # noqa: E402


class SignedSwitchTests(unittest.TestCase):
    def test_balanced_pooled_independence(self):
        data = sw.signed_switch()
        for x in sw.SIGNS:
            # Binary outcome is evenly split for both inputs.
            self.assertEqual(sw.mean(data, x), Fraction(0))
        self.assertEqual(sw.summarize(data), sw.Result(0, -1, 1))

    def test_each_signed_cell(self):
        for row in sw.signed_switch():
            self.assertEqual(row.y, row.x * row.s)
            self.assertEqual(sw.mean(sw.signed_switch(), row.x, row.s), row.x * row.s)

    def test_independent_outcome_negative(self):
        data = sw.independent_outcome()
        self.assertEqual(len(data), 8)
        for x in sw.SIGNS:
            for s in sw.SIGNS:
                self.assertEqual(sw.mean(data, x, s), 0)
        self.assertEqual(sw.summarize(data), sw.Result(0, 0, 0))

    def test_irrelevant_label_negative(self):
        data = sw.irrelevant_label()
        self.assertEqual(len(data), 8)
        self.assertEqual(sw.summarize(data), sw.Result(0, 0, 0))
        for x in sw.SIGNS:
            for y in sw.SIGNS:
                base = sum(r.weight for r in sw.signed_switch() if (r.x, r.y) == (x, y))
                other = sum(r.weight for r in data if (r.x, r.y) == (x, y))
                self.assertEqual(other, 2 * base)

    def test_fixed_sign_positive(self):
        self.assertEqual(sw.summarize(sw.fixed_sign()), sw.Result(1, 1, 1))

    def test_imbalance_formula(self):
        for plus, minus in [(1, 1), (3, 1), (1, 3), (7, 5), (1001, 2)]:
            expected = Fraction(plus - minus, plus + minus)
            self.assertEqual(sw.summarize(sw.signed_switch(plus, minus)),
                             sw.Result(expected, -1, 1))

    def test_order_and_common_scaling_invariance(self):
        data = sw.signed_switch(7, 2)
        scaled = tuple(sw.Row(r.x, r.s, r.y, 19 * r.weight) for r in reversed(data))
        self.assertEqual(sw.summarize(iter(data)), sw.summarize(scaled))

    def test_exact_fraction_types(self):
        result = sw.summarize(sw.signed_switch(7, 5))
        self.assertEqual(result.pooled, Fraction(1, 6))
        for value in (result.pooled, result.minus, result.plus):
            self.assertIsInstance(value, Fraction)

    def test_bad_inputs_rejected(self):
        for args in [(0, 1, 1), (1, True, 1), (1, 1, 0), (1, 1, 1, 0),
                     (1, 1, 1, -1), (1, 1, 1, 1.5)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                sw.Row(*args)
        for invalid in (0, 2, True, 1.5):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                sw.mean(sw.signed_switch(), invalid)
        with self.assertRaises(ValueError):
            sw.mean(sw.signed_switch(), 1, 0)
        with self.assertRaises(ValueError):
            sw.signed_switch(0, 1)

    def test_empty_condition_rejected(self):
        with self.assertRaisesRegex(ValueError, "empty conditioning cell"):
            sw.mean([sw.Row(1, 1, 1)], -1, 1)
        with self.assertRaises(ValueError):
            sw.summarize([])

    def test_wrong_expectation_fails_even_without_assert(self):
        with self.assertRaises(RuntimeError):
            sw.check_case("intentional mismatch", sw.signed_switch(), sw.Result(1, 1, 1))

    def test_cli_regular_and_optimized(self):
        for flags in ([], ["-O"]):
            with self.subTest(flags=flags):
                proc = subprocess.run(
                    [sys.executable, *flags, str(ROOT / "examples/signed_switch.py")],
                    capture_output=True, text=True, check=True,
                )
                self.assertEqual(proc.stderr, "")
                self.assertEqual(proc.stdout.count("PASS"), 5)
                self.assertIn("not gravity evidence", proc.stdout)
                self.assertIn("All five constructed cases matched", proc.stdout)


if __name__ == "__main__":
    unittest.main()
