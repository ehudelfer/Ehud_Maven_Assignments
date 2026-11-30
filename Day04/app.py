import re

from flask import Flask, render_template, request

if __package__:
    from .investment_calculator import MAX_INVESTMENT_YEARS, calculate_investment
else:
    from investment_calculator import MAX_INVESTMENT_YEARS, calculate_investment

app = Flask(__name__)

FIELDS = ("starting_budget", "years", "monthly_investment", "annual_interest_rate")
FIELD_LABELS = {
    "starting_budget": "Initial principal",
    "years": "Investment horizon",
    "monthly_investment": "Monthly contribution",
    "annual_interest_rate": "Expected annual return",
}
COMPARISONS = {
    "bank": ("Bank deposit (3.5%)", 3.5),
    "sp500": ("S&P 500 (9%)", 9),
}


def parse_number(value, allow_percent=False):
    if allow_percent and value.endswith("%"):
        value = value[:-1].strip()
    if "," in value:
        if not re.fullmatch(r"[+-]?\d{1,3}(?:,\d{3})+(?:\.\d*)?(?:[eE][+-]?\d+)?", value):
            raise ValueError("Invalid thousands grouping.")
        value = value.replace(",", "")
    return float(value)


@app.route("/", methods=["GET", "POST"])
def index():
    form = {}
    result = None
    error = None

    if request.method == "POST":
        form = {name: request.form.get(name, "").strip() for name in FIELDS}
        form["return_option"] = request.form.get("return_option", "custom")
        values = {}
        if form["return_option"] not in ("custom", *COMPARISONS):
            error = "Please select a valid return option."
        for field in FIELDS if error is None else ():
            try:
                if field == "years":
                    values[field] = int(form[field])
                elif field == "annual_interest_rate" and form["return_option"] != "custom":
                    values[field] = COMPARISONS[form["return_option"]][1]
                else:
                    values[field] = parse_number(
                        form[field], allow_percent=field == "annual_interest_rate"
                    )
            except ValueError:
                error = f"{FIELD_LABELS[field]}: please enter valid numbers"
                if field == "years":
                    error += " (years must be a whole number)"
                error += "."
                break

        if error is None:
            start = values["starting_budget"]
            years = values["years"]
            monthly = values["monthly_investment"]
            annual_rate = values["annual_interest_rate"]
            try:
                if years > MAX_INVESTMENT_YEARS:
                    raise ValueError(
                        f"Investment duration cannot exceed {MAX_INVESTMENT_YEARS} years."
                    )
                final, yearly, contributions, interest = calculate_investment(
                    start, years, monthly, annual_rate
                )
            except ValueError as exc:
                error = str(exc)
            else:
                result = {
                    "final": final,
                    "contributions": contributions,
                    "interest": interest,
                    "rows": list(enumerate(yearly, start=1)),
                    "labels": list(range(years + 1)),
                    "portfolio": [round(v, 2) for v in [start, *yearly]],
                    "invested": [
                        round(start + monthly * 12 * y, 2)
                        for y in range(years + 1)
                    ],
                    "comparisons": [],
                }
                for label, rate in COMPARISONS.values():
                    try:
                        comparison_final, comparison_yearly, _, _ = calculate_investment(
                            start, years, monthly, rate
                        )
                    except ValueError as exc:
                        result["comparisons"].append({"label": label, "error": str(exc)})
                    else:
                        result["comparisons"].append(
                            {
                                "label": label,
                                "final": comparison_final,
                                "portfolio": [
                                    round(value, 2) for value in [start, *comparison_yearly]
                                ],
                            }
                        )

    return render_template(
        "index.html",
        form=form,
        result=result,
        error=error,
        max_years=MAX_INVESTMENT_YEARS,
    )


if __name__ == "__main__":
    app.run()
