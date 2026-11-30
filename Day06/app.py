import csv
import io
import re

from flask import Flask, Response, render_template, request

if __package__:
    from .investment_calculator import (
        DEFAULT_INFLATION_RATE, MAX_INVESTMENT_YEARS,
        calculate_schedule, find_goal_year,
    )
else:
    from investment_calculator import (
        DEFAULT_INFLATION_RATE, MAX_INVESTMENT_YEARS,
        calculate_schedule, find_goal_year,
    )

app = Flask(__name__)

FIELDS = (
    "starting_budget", "years", "monthly_investment", "annual_interest_rate",
    "inflation_rate", "savings_goal",
)
FIELD_LABELS = {
    "starting_budget": "Initial principal",
    "years": "Investment horizon",
    "monthly_investment": "Monthly contribution",
    "annual_interest_rate": "Expected annual return",
    "inflation_rate": "Annual inflation rate",
    "savings_goal": "Savings goal",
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


def read_form(data):
    form = {name: data.get(name, "").strip() for name in FIELDS}
    form["return_option"] = data.get("return_option", "custom")
    return form


def calculate_from_form(form):
    if form["return_option"] not in ("custom", *COMPARISONS):
        raise ValueError("Please select a valid return option.")
    values = {}
    for field in FIELDS:
        try:
            if field == "years":
                values[field] = int(form[field])
            elif field == "annual_interest_rate" and form["return_option"] != "custom":
                values[field] = COMPARISONS[form["return_option"]][1]
            elif field == "inflation_rate" and not form[field]:
                values[field] = DEFAULT_INFLATION_RATE
            elif field == "savings_goal" and not form[field]:
                values[field] = None
            else:
                values[field] = parse_number(
                    form[field], allow_percent=field in ("annual_interest_rate", "inflation_rate")
                )
        except ValueError as exc:
            message = f"{FIELD_LABELS[field]}: please enter valid numbers"
            if field == "years":
                message += " (years must be a whole number)"
            raise ValueError(message + ".") from exc

    schedule = calculate_schedule(
        values["starting_budget"], values["years"], values["monthly_investment"],
        values["annual_interest_rate"], values["inflation_rate"],
    )
    goal = values["savings_goal"]
    goal_year = find_goal_year(schedule, goal) if goal is not None else None
    return values, schedule, goal_year


@app.route("/", methods=["GET", "POST"])
def index():
    form = {"inflation_rate": str(DEFAULT_INFLATION_RATE)}
    result = None
    error = None

    if request.method == "POST":
        form = read_form(request.form)
        try:
            values, schedule, goal_year = calculate_from_form(form)
        except ValueError as exc:
            error = str(exc)
        else:
            final = schedule[-1]
            if form["return_option"] == "custom":
                selected_label = f"Custom return ({values['annual_interest_rate']}%)"
            else:
                selected_label = COMPARISONS[form["return_option"]][0]
            result = {
                "final": final.nominal,
                "contributions": final.principal,
                "interest": final.interest,
                "real_final": final.real,
                "goal": values["savings_goal"],
                "goal_year": goal_year,
                "rows": schedule,
                "labels": [row.year for row in schedule],
                "selected_label": selected_label,
                "portfolio": [round(row.nominal, 2) for row in schedule],
            }

    return render_template(
        "index.html",
        form=form,
        result=result,
        error=error,
        max_years=MAX_INVESTMENT_YEARS,
    )


@app.post("/export")
def export_csv():
    try:
        _, schedule, _ = calculate_from_form(read_form(request.form))
    except ValueError as exc:
        return Response(f"Invalid input: {exc}", status=400, mimetype="text/plain")

    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(
        ["Year", "Principal Invested", "Interest Earned", "Nominal Portfolio Value", "Real Value"]
    )
    for row in schedule:
        writer.writerow([row.year, *(f"{value:.2f}" for value in row[1:])])
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": 'attachment; filename="investment_schedule.csv"'},
    )


if __name__ == "__main__":
    app.run()
