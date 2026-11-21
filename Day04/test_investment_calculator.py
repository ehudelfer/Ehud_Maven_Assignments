"""Tests for investment calculations, plotting, and the command-line interface."""

import importlib.util
import io
import math
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import matplotlib

matplotlib.use("Agg")


DAY04_DIR = Path(__file__).resolve().parent
if str(DAY04_DIR) not in sys.path:
    sys.path.insert(0, str(DAY04_DIR))

import investment_calculator as day04_calculator


day03_path = DAY04_DIR.parent / "Day03" / "investment_calculator.py"
spec = importlib.util.spec_from_file_location("day03_investment_calculator", day03_path)
if spec is None or spec.loader is None:
    raise ImportError(f"Unable to load calculator from {day03_path}")
day03_calculator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(day03_calculator)
CALCULATORS = (day03_calculator, day04_calculator)


class InvestmentCalculatorTests(unittest.TestCase):
    def test_zero_interest_and_month_end_contributions(self):
        monthly_rate = 0.12 / 12
        expected_final = 1000 * (1 + monthly_rate) ** 12 + 100 * sum(
            (1 + monthly_rate) ** month for month in range(12)
        )

        for calculator in CALCULATORS:
            with self.subTest(calculator=calculator.__name__):
                final, yearly, contributions, interest = (
                    calculator.calculate_investment(1000, 1, 100, 12)
                )
                self.assertAlmostEqual(final, expected_final)
                self.assertEqual(yearly, [final])
                self.assertEqual(contributions, 2200)
                self.assertAlmostEqual(interest, final - contributions)

                final, yearly, contributions, interest = (
                    calculator.calculate_investment(1000, 2, 100, 0)
                )
                self.assertEqual(yearly, [2200, 3400])
                self.assertEqual((final, contributions, interest), (3400, 3400, 0))

    def test_zero_starting_budget(self):
        for calculator in CALCULATORS:
            with self.subTest(calculator=calculator.__name__):
                final, yearly, contributions, interest = (
                    calculator.calculate_investment(0, 1, 100, 0)
                )
                self.assertEqual(
                    (final, yearly, contributions, interest), (1200, [1200], 1200, 0)
                )

    def test_zero_monthly_contribution(self):
        for calculator in CALCULATORS:
            with self.subTest(calculator=calculator.__name__):
                final, yearly, contributions, interest = (
                    calculator.calculate_investment(1000, 1, 0, 12)
                )
                self.assertAlmostEqual(final, 1000 * (1 + 0.12 / 12) ** 12)
                self.assertEqual(yearly, [final])
                self.assertEqual(contributions, 1000)
                self.assertAlmostEqual(interest, final - contributions)

    def test_single_year_duration_returns_one_year_end_balance(self):
        for calculator in CALCULATORS:
            with self.subTest(calculator=calculator.__name__):
                final, yearly, _, _ = calculator.calculate_investment(500, 1, 25, 0)
                self.assertEqual(yearly, [800])
                self.assertEqual(final, yearly[0])

    def test_negative_financial_inputs_raise_value_error(self):
        cases = [
            ((-1, 1, 0, 0), "Starting budget"),
            ((0, 1, -1, 0), "Monthly contribution"),
            ((0, 1, 0, -1), "Annual interest rate"),
        ]
        for calculator in CALCULATORS:
            for args, message in cases:
                with self.subTest(calculator=calculator.__name__, args=args):
                    with self.assertRaisesRegex(ValueError, message):
                        calculator.calculate_investment(*args)

    def test_invalid_year_values_raise_value_error(self):
        cases = [
            (0, "at least 1 year"),
            (-1, "at least 1 year"),
            (1.5, "whole number"),
            (True, "whole number"),
            (False, "whole number"),
        ]
        for calculator in CALCULATORS:
            for years, message in cases:
                with self.subTest(calculator=calculator.__name__, years=years):
                    with self.assertRaisesRegex(ValueError, message):
                        calculator.calculate_investment(0, years, 0, 0)

    def test_day04_duration_limit_accepts_100_and_rejects_101(self):
        final, yearly, _, _ = day04_calculator.calculate_investment(0, 100, 0, 0)
        self.assertEqual(final, 0)
        self.assertEqual(len(yearly), 100)
        with self.assertRaisesRegex(ValueError, "cannot exceed 100 years"):
            day04_calculator.calculate_investment(0, 101, 0, 0)

    def test_non_finite_financial_inputs_raise_value_error(self):
        for calculator in CALCULATORS:
            for value in (math.nan, math.inf, -math.inf):
                for position, field in enumerate(
                    ("starting budget", "monthly contribution", "annual interest rate")
                ):
                    args = [0, 1, 0, 0]
                    args[position if position == 0 else position + 1] = value
                    with self.subTest(
                        calculator=calculator.__name__, field=field, value=value
                    ):
                        with self.assertRaisesRegex(ValueError, "finite"):
                            calculator.calculate_investment(*args)

    def test_numeric_overflow_raises_value_error(self):
        cases = [
            ((10**400, 1, 0, 0), "large"),
            ((0, 1, 10**400, 0), "large"),
            ((0, 1, 0, 10**400), "large"),
            ((1e308, 1, 0, 1000), "large"),
            ((0, 1, 1e308, 0), "large"),
            ((1, 1, 0, 1e308), "large"),
        ]
        for calculator in CALCULATORS:
            for args, message in cases:
                with self.subTest(calculator=calculator.__name__, args=args):
                    with self.assertRaisesRegex(ValueError, message):
                        calculator.calculate_investment(*args)

    def test_graph_plots_exact_principal_and_portfolio_series(self):
        for calculator in CALCULATORS:
            with self.subTest(calculator=calculator.__name__):
                try:
                    with patch.object(calculator.plt, "show") as show:
                        calculator.show_budget_graph(1000, 2, 100, [2300, 3700])
                        axes = calculator.plt.gca()
                        self.assertEqual(list(axes.lines[0].get_xdata()), [0, 1, 2])
                        self.assertEqual(list(axes.lines[0].get_ydata()), [1000, 2200, 3400])
                        self.assertEqual(axes.lines[0].get_label(), "Total Principal Invested")
                        self.assertEqual(list(axes.lines[1].get_xdata()), [0, 1, 2])
                        self.assertEqual(list(axes.lines[1].get_ydata()), [1000, 2300, 3700])
                        self.assertEqual(
                            axes.lines[1].get_label(), "Portfolio Value (with Interest)"
                        )
                        show.assert_called_once_with()
                finally:
                    calculator.plt.close("all")

    def test_main_formats_summary_without_opening_a_gui(self):
        for calculator in CALCULATORS:
            with self.subTest(calculator=calculator.__name__):
                try:
                    with patch("builtins.input", side_effect=["1000", "1", "100", "0"]):
                        with patch("sys.stdout", new_callable=io.StringIO) as output:
                            with patch.object(calculator.plt, "show") as show:
                                calculator.main()
                    self.assertIn("Year  1: $2,200.00", output.getvalue())
                    self.assertIn("Total Principal Invested: $2,200.00", output.getvalue())
                    self.assertIn("Total Interest Earned:   $0.00", output.getvalue())
                    self.assertIn("Final Portfolio Value:   $2,200.00", output.getvalue())
                    show.assert_called_once_with()
                finally:
                    calculator.plt.close("all")

    def test_main_reprompts_after_invalid_input_and_duration(self):
        inputs = [
            "not-a-number",
            "1000",
            "101",
            "100",
            "0",
            "1000",
            "1",
            "100",
            "0",
        ]
        try:
            with patch("builtins.input", side_effect=inputs) as user_input:
                with patch("sys.stdout", new_callable=io.StringIO) as output:
                    with patch.object(day04_calculator.plt, "show") as show:
                        day04_calculator.main()
            self.assertEqual(user_input.call_count, len(inputs))
            self.assertEqual(output.getvalue().count("Invalid input"), 2)
            self.assertIn("cannot exceed 100 years", output.getvalue())
            self.assertIn("Final Portfolio Value:   $2,200.00", output.getvalue())
            show.assert_called_once_with()
        finally:
            day04_calculator.plt.close("all")


if __name__ == "__main__":
    unittest.main()
