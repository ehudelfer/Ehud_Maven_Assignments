"""Tests for the Flask investment application."""

import json
import re
import sys
import unittest
from pathlib import Path


DAY04_DIR = Path(__file__).resolve().parent
if str(DAY04_DIR) not in sys.path:
    sys.path.insert(0, str(DAY04_DIR))

import app as web_app


class InvestmentAppTests(unittest.TestCase):
    def setUp(self):
        self.client = web_app.app.test_client()
        self.values = {
            "starting_budget": "1000",
            "years": "1",
            "monthly_investment": "100",
            "annual_interest_rate": "12",
        }

    def test_get_displays_form_without_results(self):
        response = self.client.get("/")
        text = response.get_data(as_text=True)
        self.assertEqual(response.status_code, 200)
        for field in self.values:
            self.assertIn(f'name="{field}"', text)
        for field in ("starting_budget", "monthly_investment", "annual_interest_rate"):
            self.assertRegex(text, rf'type="text"[^>]*name="{field}"')
        self.assertIn('name="years" step="1" min="1" max="100"', text)
        self.assertIn("<form", text)
        self.assertNotIn("Final Portfolio Value", text)
        self.assertNotIn('<canvas id="chart"', text)

    def test_valid_post_displays_formatted_summary_and_chart_datasets(self):
        response = self.client.post("/", data=self.values)
        text = response.get_data(as_text=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn("Final Portfolio Value", text)
        self.assertIn("$2,395.08", text)
        self.assertIn("Total Principal Invested", text)
        self.assertIn("$2,200.00", text)
        self.assertIn("Total Interest Earned", text)
        self.assertIn("$195.08", text)
        self.assertIn("labels: [0, 1]", text)
        self.assertIn(
            '{ label: "Total Principal Invested", data: [1000.0, 2200.0]', text
        )
        self.assertIn(
            '{ label: "Portfolio Value (with Interest)", data: [1000.0, 2395.08]', text
        )

    def test_formatted_inputs_and_comparison_datasets(self):
        response = self.client.post(
            "/",
            data={
                **self.values,
                "starting_budget": "1,000",
                "monthly_investment": "100.00",
                "annual_interest_rate": "5%",
            },
        )
        text = response.get_data(as_text=True)
        self.assertIn('value="1,000"', text)
        self.assertIn('value="5%"', text)
        self.assertIn(
            '{ label: "Bank deposit (3.5%)", data: [1000.0, 2255.01]', text
        )
        self.assertIn(
            '{ label: "S\\u0026P 500 (9%)", data: [1000.0, 2344.57]', text
        )
        self.assertIn("$2,255.01", text)
        self.assertIn("$2,344.57", text)

    def test_invalid_input_identifies_field_and_rejects_bad_grouping(self):
        for field, value, label in (
            ("starting_budget", "10,00", "Initial principal"),
            ("monthly_investment", "1,2,3", "Monthly contribution"),
            ("annual_interest_rate", "5%%", "Expected annual return"),
            ("years", "1.5", "Investment horizon"),
        ):
            with self.subTest(field=field):
                response = self.client.post("/", data={**self.values, field: value})
                text = response.get_data(as_text=True)
                self.assertIn(f"{label}: please enter valid numbers", text)
                self.assertIn(f'value="{value}"', text)
                self.assertNotIn("Final Portfolio Value", text)

    def test_preset_can_be_selected_without_entering_a_return(self):
        for option, final in (("bank", "$2,255.01"), ("sp500", "$2,344.57")):
            with self.subTest(option=option):
                response = self.client.post(
                    "/",
                    data={
                        **self.values,
                        "return_option": option,
                        "annual_interest_rate": "",
                    },
                )
                text = response.get_data(as_text=True)
                self.assertIn(f'<option value="{option}" selected>', text)
                self.assertIn(f"Final Portfolio Value<strong>{final}</strong>", text)
                self.assertIn("Preset comparisons", text)

    def test_comparison_chart_covers_a_30_year_horizon(self):
        response = self.client.post("/", data={**self.values, "years": "30"})
        text = response.get_data(as_text=True)
        for label, rate in (("Bank deposit (3.5%)", 3.5), ("S\\u0026P 500 (9%)", 9)):
            with self.subTest(label=label):
                match = re.search(
                    r'(?<=data: )\[[^]]+\]',
                    text.split(f'{{ label: "{label}",', 1)[1],
                )
                self.assertIsNotNone(match)
                values = json.loads(match.group())
                self.assertEqual(len(values), 31)
                for year in (0, 20, 30):
                    monthly_rate = rate / 100 / 12
                    growth = (1 + monthly_rate) ** (12 * year)
                    expected = 1000 * growth + 100 * (growth - 1) / monthly_rate
                    self.assertAlmostEqual(values[year], expected, delta=0.0051)

    def test_invalid_return_option_is_rejected(self):
        response = self.client.post("/", data={**self.values, "return_option": "other"})
        text = response.get_data(as_text=True)
        self.assertIn("Please select a valid return option.", text)
        self.assertNotIn("Final Portfolio Value", text)

    def test_unrepresentable_comparisons_do_not_hide_custom_result(self):
        response = self.client.post(
            "/",
            data={
                **self.values,
                "starting_budget": "1e308",
                "monthly_investment": "0",
                "years": "100",
                "annual_interest_rate": "0",
            },
        )
        text = response.get_data(as_text=True)
        self.assertIn("Final Portfolio Value", text)
        self.assertIn("S&amp;P 500 (9%)", text)
        self.assertIn("too large to calculate", text)
        self.assertNotIn('{ label: "S\\u0026P 500 (9%)", data:', text)

    def test_invalid_posts_show_errors_and_preserve_entered_values(self):
        cases = [
            ({"starting_budget": ""}, "valid numbers"),
            ({"years": ""}, "valid numbers"),
            ({"monthly_investment": ""}, "valid numbers"),
            ({"annual_interest_rate": ""}, "valid numbers"),
            ({"years": "not-a-number"}, "valid numbers"),
            ({"years": "1.5"}, "valid numbers"),
            ({"years": "nan"}, "valid numbers"),
            ({"years": "inf"}, "valid numbers"),
            ({"years": "1e999"}, "valid numbers"),
            ({"years": "0"}, "at least 1 year"),
            ({"years": "-1"}, "at least 1 year"),
            ({"starting_budget": "-2"}, "cannot be negative"),
            ({"monthly_investment": "-2"}, "cannot be negative"),
            ({"annual_interest_rate": "-2"}, "cannot be negative"),
            ({"starting_budget": "nan"}, "finite"),
            ({"monthly_investment": "inf"}, "finite"),
            ({"annual_interest_rate": "-inf"}, "finite"),
            ({"starting_budget": "1e999"}, "finite"),
            ({"starting_budget": "1e308", "annual_interest_rate": "1000"}, "large"),
            ({"years": "101"}, "100 years"),
        ]
        for changed, message in cases:
            with self.subTest(changed=changed):
                values = {**self.values, **changed}
                response = self.client.post("/", data=values)
                text = response.get_data(as_text=True)
                self.assertEqual(response.status_code, 200)
                self.assertIn(message, text)
                self.assertNotIn("Final Portfolio Value", text)
                for field, value in values.items():
                    self.assertIn(f'name="{field}"', text)
                    self.assertIn(f'value="{value}"', text)

    def test_non_finite_values_are_rejected_for_all_numeric_fields(self):
        for field in ("starting_budget", "monthly_investment", "annual_interest_rate"):
            for value in ("nan", "inf", "-inf", "1e999"):
                with self.subTest(field=field, value=value):
                    response = self.client.post("/", data={**self.values, field: value})
                    text = response.get_data(as_text=True)
                    self.assertIn("finite", text)
                    self.assertIn(f'name="{field}"', text)
                    self.assertIn(f'value="{value}"', text)

    def test_web_duration_limit_accepts_100_and_rejects_101(self):
        accepted = self.client.post(
            "/", data={**self.values, "years": "100", "annual_interest_rate": "0"}
        )
        self.assertEqual(accepted.status_code, 200)
        self.assertIn(b"Final Portfolio Value", accepted.data)

        rejected = self.client.post("/", data={**self.values, "years": "101"})
        text = rejected.get_data(as_text=True)
        self.assertIn("100 years", text)
        self.assertIn('name="years"', text)
        self.assertIn('value="101"', text)
        self.assertNotIn("Final Portfolio Value", text)

    def test_debug_mode_is_disabled_by_default(self):
        self.assertFalse(web_app.app.debug)


if __name__ == "__main__":
    unittest.main()
