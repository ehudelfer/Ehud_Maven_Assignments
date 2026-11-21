"""Tests for the Flask investment application."""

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
