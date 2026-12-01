import unittest

from evaluation import evaluate


class SaraNumericTests(unittest.TestCase):
    def test_decimal_points_preserve_the_value_in_dollars(self):
        for prediction, expected in [("$100.00", 1), ("$1.00", 0)]:
            with self.subTest(prediction=prediction):
                self.assertEqual(evaluate("sara_numeric", [prediction], ["$100"]), expected)

    def test_amount_first_with_grouping_and_trailing_punctuation(self):
        answers = ["$27181", "$62000", "$19039"]
        predictions = ["$27,181.00 is due in 2015.", "$62,000.", "$19039"]
        self.assertEqual(evaluate("sara_numeric", predictions, answers), 1)

    def test_fractional_values_across_the_tolerance_threshold(self):
        answers = ["$1,000.50", "$1,000.50"]
        predictions = ["$900.75", "$900.25"]
        self.assertEqual(evaluate("sara_numeric", predictions, answers), 0.5)

    def test_both_tolerance_boundaries_are_inclusive(self):
        for prediction, expected in [("90.00", 1), ("89.99", 0), ("110.00", 1), ("110.01", 0)]:
            with self.subTest(prediction=prediction):
                self.assertEqual(evaluate("sara_numeric", [prediction], ["$100"]), expected)

    def test_zero_requires_an_explicit_zero_amount(self):
        for prediction, expected in [("$0.00", 1), ("$.01", 0), ("", 0), ("unknown", 0)]:
            with self.subTest(prediction=prediction):
                self.assertEqual(evaluate("sara_numeric", [prediction], ["$0"]), expected)

    def test_signed_amounts(self):
        for prediction in ["-$100.00", "$-100.00", "−$100"]:
            with self.subTest(prediction=prediction):
                self.assertEqual(evaluate("sara_numeric", [prediction], ["$100"]), 0)
                self.assertEqual(evaluate("sara_numeric", [prediction], ["-$100"]), 1)
