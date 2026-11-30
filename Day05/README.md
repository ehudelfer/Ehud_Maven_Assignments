# Day04 Investment Test Update

The original combined Day04 test file was split into two focused suites for the
calculator and Flask app. The command-line program also displays an error and
asks for all inputs again after invalid input. Both suites can be run from the
repository root or from inside `Day04`.

## Initial prompt

> Act as a Senior Python QA Engineer. Refactor the existing combined test file
> `Day04/test_investment_app.py` by splitting it into **two separate, focused
> test files** inside the `Day04` folder to fulfill the course assignment
> requirements:
>
> 1. **`Day04/test_investment_calculator.py` (Local Business Logic & Matplotlib
>    Visualization):**
>    - Extract and expand the unit tests targeting
>      `Day04/investment_calculator.py` (and `Day03/investment_calculator.py`
>      if present).
>    - **Financial Math & Edge Cases:** Verify zero interest (`0%`), monthly
>      compounding with month-end contributions, zero starting budget, zero
>      monthly contributions, and single-year duration (`years = 1`).
>    - **Strict Input Validation (`ValueError`):** Test negative monetary/rate
>      values, invalid `years` (`0`, negative, floats, and `bool` such as
>      `True`/`False`), non-finite inputs (`math.nan`, `math.inf`, `-math.inf`),
>      and numeric overflow (`1e308`, `10**400`).
>    - **Visualization & CLI (Headless/Mocked):** Mock `plt.show` and
>      `builtins.input` to verify that `show_budget_graph` plots the exact
>      principal vs. portfolio data series and `main()` formats the summary
>      output without opening GUI windows or blocking on user input.
>
> 2. **`Day04/test_app.py` (Flask Web Application Interface):**
>    - Extract and expand the unit tests targeting the Flask application in
>      `Day04/app.py` (which renders `Day04/templates/`) using
>      `app.test_client()`.
>    - **GET Requests:** Verify `/` renders the HTML form (`200 OK`) with
>      expected input fields and hides results prior to submission.
>    - **Valid POST Requests:** Verify calculation results (`Final Portfolio
>      Value`, `Total Principal Invested`, `Total Interest Earned`), currency
>      formatting, and embedded chart dataset labels/values in the rendered
>      HTML.
>    - **Form Validation & Boundary Limits:** Test empty fields,
>      non-numeric/float years, negative values, `nan`/`inf`/`1e999`, overflow
>      (`1e308`), and the web-specific duration cap (`years = 1000` accepted
>      vs. `years = 1001` rejected), ensuring user-entered values are preserved
>      on error.
>    - **Security Check:** Verify `app.debug` is disabled (`False`) by default.
>
> Please create `Day04/test_investment_calculator.py` and `Day04/test_app.py`,
> delete the obsolete `Day04/test_investment_app.py` file once all its tests
> are migrated, ensure imports work cleanly whether tests are run from the
> repository root or from inside `Day04/`, and run the test suite to verify
> everything passes.


## Test files

- [`test_investment_calculator.py`](https://github.com/ehudelfer/Ehud_Maven_Assignments/blob/main/Day04/test_investment_calculator.py)
  tests financial calculations and validation for the Day04 and Day03
  calculators, exact Matplotlib chart series, summary formatting, GUI-free
  plotting, the 100-year boundary, and CLI retries after invalid input.
- [`test_app.py`](https://github.com/ehudelfer/Ehud_Maven_Assignments/blob/main/Day04/test_app.py)
  tests Flask GET/POST behavior, rendered summaries and chart data, form error
  handling and preserved input values, the 100-year web limit, and disabled
  debug mode.

Run both suites from the repository root with:

```powershell
python -m unittest discover -s Day04 -p "test_*.py"
```
