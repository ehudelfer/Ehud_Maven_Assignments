"""Tests for investment calculations, plotting, and the command-line interface."""

import io
import math
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import matplotlib

matplotlib.use("Agg")


DAY06_DIR = Path(__file__).resolve().parent
if str(DAY06_DIR) not in sys.path:
    sys.path.insert(0, str(DAY06_DIR))

import investment_calculator as day06_calculator

CALCULATORS = (day06_calculator,)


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

    def test_duration_limit_accepts_100_and_rejects_101(self):
        final, yearly, _, _ = day06_calculator.calculate_investment(0, 100, 0, 0)
        self.assertEqual(final, 0)
        self.assertEqual(len(yearly), 100)
        with self.assertRaisesRegex(ValueError, "cannot exceed 100 years"):
            day06_calculator.calculate_investment(0, 101, 0, 0)

    def test_schedule_inflation_and_yearly_breakdown(self):
        schedule = day06_calculator.calculate_schedule(1000, 2, 100, 0, 10)
        self.assertEqual(schedule[0], (0, 1000, 0, 1000, 1000))
        self.assertEqual(schedule[1][:4], (1, 2200, 0, 2200))
        self.assertAlmostEqual(schedule[1].real, 2000)
        self.assertAlmostEqual(schedule[2].real, 3400 / 1.1**2)
        zero_inflation = day06_calculator.calculate_schedule(1000, 2, 100, 12, 0)
        for row in zero_inflation:
            self.assertEqual(row.real, row.nominal)
            self.assertAlmostEqual(row.interest, row.nominal - row.principal)
        default = day06_calculator.calculate_schedule(1000, 1, 0, 0)
        self.assertAlmostEqual(default[1].real, 1000 / 1.025)

    def test_invalid_inflation_and_extreme_inflation(self):
        for rate in (-1, math.nan, math.inf, -math.inf, 10**400):
            with self.subTest(rate=rate):
                with self.assertRaisesRegex(ValueError, "Inflation rate"):
                    day06_calculator.calculate_schedule(1000, 1, 0, 0, rate)
        schedule = day06_calculator.calculate_schedule(1000, 100, 0, 0, 1e308)
        self.assertTrue(all(math.isfinite(row.real) for row in schedule))
        large_balance = day06_calculator.calculate_schedule(1e308, 2, 0, 0, 1e308)
        self.assertAlmostEqual(large_balance[2].real / 1e-304, 1)

    def test_goal_uses_first_nominal_year_end_including_start(self):
        schedule = day06_calculator.calculate_schedule(1000, 2, 100, 0, 10)
        for goal, year in ((0, 0), (1000, 0), (1001, 1), (2200, 1), (3400, 2), (3401, None)):
            with self.subTest(goal=goal):
                self.assertEqual(day06_calculator.find_goal_year(schedule, goal), year)
        for goal in (-1, math.nan, math.inf, -math.inf, 10**400):
            with self.subTest(goal=goal):
                with self.assertRaisesRegex(ValueError, "Savings goal"):
                    day06_calculator.find_goal_year(schedule, goal)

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

    def test_graph_plots_only_the_portfolio_series(self):
        for calculator in CALCULATORS:
            with self.subTest(calculator=calculator.__name__):
                try:
                    with patch.object(calculator.plt, "show") as show:
                        calculator.show_budget_graph(1000, 2, [2300, 3700])
                        axes = calculator.plt.gca()
                        self.assertEqual(len(axes.lines), 1)
                        self.assertEqual(list(axes.lines[0].get_xdata()), [0, 1, 2])
                        self.assertEqual(list(axes.lines[0].get_ydata()), [1000, 2300, 3700])
                        self.assertEqual(
                            axes.lines[0].get_label(), "Portfolio Value (with Interest)"
                        )
                        show.assert_called_once_with()
                finally:
                    calculator.plt.close("all")

    def test_main_formats_summary_without_opening_a_gui(self):
        for calculator in CALCULATORS:
            with self.subTest(calculator=calculator.__name__):
                try:
                    with patch("builtins.input", side_effect=["1000", "1", "100", "0", "", ""]):
                        with patch("sys.stdout", new_callable=io.StringIO) as output:
                            with patch.object(calculator.plt, "show") as show:
                                calculator.main()
                    self.assertIn("Year  1: $2,200.00", output.getvalue())
                    self.assertIn("Total Principal Invested: $2,200.00", output.getvalue())
                    self.assertIn("Total Interest Earned:   $0.00", output.getvalue())
                    self.assertIn("Final Portfolio Value:   $2,200.00", output.getvalue())
                    self.assertIn("Final Real Value:        $2,146.34", output.getvalue())
                    show.assert_called_once_with()
                finally:
                    calculator.plt.close("all")

    def test_main_reports_goal_and_real_value_with_one_chart_line(self):
        try:
            with patch("builtins.input", side_effect=["1000", "1", "100", "0", "10", "2200"]):
                with patch("sys.stdout", new_callable=io.StringIO) as output:
                    with patch.object(day06_calculator.plt, "show"):
                        day06_calculator.main()
            self.assertIn("Final Real Value:        $2,000.00", output.getvalue())
            self.assertIn("Savings goal reached in year 1.", output.getvalue())
            lines = day06_calculator.plt.gca().lines
            self.assertEqual(len(lines), 1)
            self.assertEqual(list(lines[0].get_ydata()), [1000, 2200])
        finally:
            day06_calculator.plt.close("all")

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
            "",
            "",
        ]
        try:
            with patch("builtins.input", side_effect=inputs) as user_input:
                with patch("sys.stdout", new_callable=io.StringIO) as output:
                    with patch.object(day06_calculator.plt, "show") as show:
                        day06_calculator.main()
            self.assertEqual(user_input.call_count, len(inputs))
            self.assertEqual(output.getvalue().count("Invalid input"), 2)
            self.assertIn("cannot exceed 100 years", output.getvalue())
            self.assertIn("Final Portfolio Value:   $2,200.00", output.getvalue())
            show.assert_called_once_with()
        finally:
            day06_calculator.plt.close("all")


if __name__ == "__main__":
    unittest.main()
