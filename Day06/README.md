# Compound Investment Growth Simulator

Day06 extends the Day04 calculator and Flask app without changing the earlier
assignment. Select a custom annual return or an illustrative bank deposit
(3.5%) or S&P 500 (9%) return.

## Features and assumptions

- Returns compound monthly; contributions are added at the end of each month.
- The annual inflation rate defaults to 2.5%. The real value for year `n` is
  the nominal balance divided by `(1 + inflation / 100) ** n`, in today's
  dollars. Set inflation to 0% to see undiscounted values.
- An optional savings goal is checked against the selected **nominal** balance
  at the start (year 0) and each year-end. The first matching year is shown,
  or the app reports that the goal was not reached within the horizon. This
  is not an exact month-by-month milestone.
- Download CSV exports year 0 and every year-end with principal invested,
  interest earned, nominal portfolio value and real value, rounded to cents.
- The chart shows only the selected nominal portfolio value; the summary,
  table, and CSV still show principal, interest, and inflation-adjusted values.

Rates are constant illustrative assumptions, not guaranteed returns. The
calculation does not account for fees, taxes or changing market conditions.
Amounts, rates and goals must be finite and non-negative; the investment
horizon must be a whole number from 1 to 100 years.

## Setup and running

From the `Day06` folder, install the third-party dependencies:

```powershell
python -m pip install -r requirements.txt
```

Run the web app:

```powershell
python app.py
```

Open http://127.0.0.1:5000. The Flask development server is for local
development, not production hosting. The chart loads Chart.js from a CDN and
requires an internet connection; the results, table and CSV work without it.
The web form accepts comma-grouped amounts (such as `1,000`) and optional
percent signs on rates (such as `5%`).

Run the command-line version:

```powershell
python investment_calculator.py
```

Press Enter at the inflation prompt for the 2.5% default and at the savings
goal prompt to skip the goal. The CLI displays the nominal and final real
values, any milestone, and a Matplotlib chart.

## Tests

From `Day06`, run:

```powershell
python -m unittest discover -p "test_*.py"
```

The tests use Python's built-in `unittest`; no separate pytest dependency is
required.

## ASSIGNMENT PROMPTS: PEER REVIEW QA AUDIT & FEATURE EXTENSION

================================================================================
PART 1: QA & PEER-REVIEW AUDIT PROMPT
================================================================================

Act as a Senior QA Engineer and Code Reviewer. Inspect this repository—specifically focusing on the `day04` (or `Day04`) folder—to audit the project for a peer-review course assignment.

Please perform the following steps in order:

1. Explore & Identify Structure:
   - List all files inside the `day04` folder and check for leftover clutter, temporary artifacts, or unexplained files (e.g., `__pycache__`, `.DS_Store`, unused scripts, or hardcoded local paths).
   - Check if there is a `README.md` or clear documentation explaining how to set up dependencies and run the project.

2. Install & Run the Project:
   - Attempt to install required dependencies (e.g., `requirements.txt`) and run the main application(s) and any existing test suites (`pytest` / `unittest`) inside `day04`.
   - Record any runtime errors, import failures, missing dependencies, unclear startup instructions, or failing tests.

3. Report Findings & Draft a GitHub Issue:
   - If you find any issues (bugs, failing tests, unclear setup/run instructions, or unexplained clutter files like `__pycache__`), summarize them clearly and write a polite, constructive GitHub Issue (in Markdown, with a clear Title, Description, Steps to Reproduce, and Suggested Fix) ready for me to copy and paste onto the author's GitHub repository.
   - If everything runs cleanly with zero issues, propose a practical, high-value feature enhancement tailored to their `day04` project, and draft a polite GitHub Issue (Feature Request) ready to copy and paste.

================================================================================
PART 2: FEATURE EXTENSION & PROJECT UPGRADE PROMPT
================================================================================

Act as a Senior Python Full-Stack Developer. I need to complete the second part of my course assignment by extending my existing Compound Investment Growth Simulator project (`Day05/` or `Day04/`).

Please perform the following steps in order:

1. Copy the Existing Solution:
   - Copy the complete working solution from `Day05/` (or `day04/` if `Day05/` does not exist) into a new folder named `Day06/` so the original assignment folder remains completely untouched.
   - Inspect all files inside `Day06/` (`investment_calculator.py`, `app.py`, templates, tests, and `README.md`) to understand the current structure.

2. Extend the Project with Interesting New Features:
   Enhance both the core calculation logic (`investment_calculator.py`) and the Flask web interface (`app.py` & templates) with the following features:
   - Inflation-Adjusted ("Real Value") Toggle: Add an optional annual inflation rate input (defaulting to `2.5%` or toggleable on/off) that calculates and displays the inflation-adjusted purchasing power alongside the nominal portfolio value, adding a third comparison curve to the chart.
   - Savings Goal & Milestone Tracker: Allow the user to enter an optional target financial goal (e.g., `$100,000`), automatically calculate which year the portfolio crosses that milestone, and display a clear milestone badge/callout on the results screen.
   - CSV Export of Year-by-Year Breakdown: Add a "Download CSV" button on the web results page so users can export the complete year-by-year investment schedule (Year, Principal Invested, Interest Earned, Nominal Portfolio Value, Real Value) to a spreadsheet.

3. Dependencies, Tests & Documentation:
   - Create `Day06/requirements.txt`: Inspect all third-party libraries imported across `Day06/` (such as `flask`, `matplotlib`, `pytest`, etc.) and list them cleanly in `Day06/requirements.txt`.
   - Update Unit & Web Tests: Extend the existing test suite in `Day06/` to thoroughly cover the new inflation calculation, goal-milestone detection, and CSV export endpoint, then run the full test suite to confirm all tests pass.
   - Update `Day06/README.md`: Document the new features, setup instructions (`pip install -r requirements.txt`), and how to run both the CLI and web app.