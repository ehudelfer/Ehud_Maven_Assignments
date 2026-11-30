import math
from typing import NamedTuple, Optional

import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

MAX_INVESTMENT_YEARS = 100
DEFAULT_INFLATION_RATE = 2.5


class YearlyRecord(NamedTuple):
    year: int
    principal: float
    interest: float
    nominal: float
    real: float


def calculate_investment(
    starting_budget: float,
    years: int,
    monthly_investment: float,
    annual_interest_rate: float,
) -> tuple[float, list[float], float, float]:
    """Calculate compound investment growth over time.

    Assumes monthly contributions are added at the end of each month.

    Raises:
        ValueError: If inputs are invalid or the result is too large.

    Returns:
        tuple containing:
        - final_budget (float)
        - yearly_budgets (list[float])
        - total_contributions (float)
        - total_interest_earned (float)
    """
    for value in (starting_budget, monthly_investment, annual_interest_rate):
        try:
            finite = math.isfinite(value)
        except OverflowError as error:
            raise ValueError("Input is too large to calculate.") from error
        if not finite:
            raise ValueError("All monetary amounts and the interest rate must be finite.")
    if starting_budget < 0:
        raise ValueError("Starting budget cannot be negative.")
    if not isinstance(years, int) or isinstance(years, bool):
        raise ValueError("Investment duration must be a whole number of years.")
    if years <= 0:
        raise ValueError("Investment duration must be at least 1 year.")
    if years > MAX_INVESTMENT_YEARS:
        raise ValueError(
            f"Investment duration cannot exceed {MAX_INVESTMENT_YEARS} years."
        )
    if monthly_investment < 0:
        raise ValueError("Monthly contribution cannot be negative.")
    if annual_interest_rate < 0:
        raise ValueError("Annual interest rate cannot be negative.")

    monthly_interest_rate = annual_interest_rate / 100 / 12
    budget = starting_budget
    yearly_budgets = []

    for _ in range(years):
        for _ in range(12):
            budget *= 1 + monthly_interest_rate
            budget += monthly_investment
            if not math.isfinite(budget):
                raise ValueError("Result is too large to calculate.")
        yearly_budgets.append(budget)

    total_contributions = starting_budget + (monthly_investment * 12 * years)
    if not math.isfinite(total_contributions):
        raise ValueError("Result is too large to calculate.")
    total_interest_earned = budget - total_contributions

    return budget, yearly_budgets, total_contributions, total_interest_earned


def calculate_schedule(
    starting_budget: float,
    years: int,
    monthly_investment: float,
    annual_interest_rate: float,
    inflation_rate: float = DEFAULT_INFLATION_RATE,
) -> list[YearlyRecord]:
    """Return year-zero and year-end values, with real values in today's dollars."""
    try:
        finite = math.isfinite(inflation_rate)
    except OverflowError as error:
        raise ValueError("Inflation rate is too large to calculate.") from error
    if not finite or inflation_rate < 0:
        raise ValueError("Inflation rate must be finite and non-negative.")

    _, yearly, _, _ = calculate_investment(
        starting_budget, years, monthly_investment, annual_interest_rate
    )
    inflation_factor = 1 + inflation_rate / 100
    schedule = []
    for year, nominal in enumerate([starting_budget, *yearly]):
        real = nominal
        for _ in range(year):
            real /= inflation_factor
        principal = starting_budget + monthly_investment * 12 * year
        schedule.append(
            YearlyRecord(year, principal, nominal - principal, nominal, real)
        )
    return schedule


def find_goal_year(schedule: list[YearlyRecord], goal: float) -> Optional[int]:
    """Find the first year-end (or year zero) meeting a nominal savings goal."""
    try:
        finite = math.isfinite(goal)
    except OverflowError as error:
        raise ValueError("Savings goal is too large to calculate.") from error
    if not finite or goal < 0:
        raise ValueError("Savings goal must be finite and non-negative.")
    return next((row.year for row in schedule if row.nominal >= goal), None)


def show_budget_graph(
    starting_budget: float,
    years: int,
    yearly_budgets: list[float],
) -> None:
    """Plot the selected compound portfolio growth over time."""
    years_list = list(range(years + 1))

    plt.figure(figsize=(10, 6))
    plt.plot(
        years_list,
        [starting_budget, *yearly_budgets],
        label="Portfolio Value (with Interest)",
        color="#2ca02c",
        linewidth=2.5,
    )
    plt.title("Compound Investment Growth Over Time", fontsize=14, fontweight="bold")
    plt.xlabel("Year", fontsize=11)
    plt.ylabel("Portfolio Value ($)", fontsize=11)
    plt.grid(True, linestyle=":", alpha=0.6)
    plt.legend(fontsize=10)

    # Format Y-axis with currency symbols
    formatter = ticker.StrMethodFormatter("${x:,.0f}")
    plt.gca().yaxis.set_major_formatter(formatter)

    plt.tight_layout()
    plt.show()


def main() -> None:
    print("==================================================")
    print("      🌱 Compound Investment Growth Simulator     ")
    print("==================================================\n")

    while True:
        try:
            starting_budget = float(input("Initial principal ($): "))
            years = int(
                input(f"Investment horizon (years, maximum {MAX_INVESTMENT_YEARS}): ")
            )
            monthly_investment = float(input("Monthly contribution ($): "))
            annual_interest_rate = float(input("Expected annual return (%): "))
            calculate_investment(
                starting_budget, years, monthly_investment, annual_interest_rate
            )
            inflation_input = input("Annual inflation rate (%; default 2.5): ").strip()
            inflation_rate = (
                float(inflation_input) if inflation_input else DEFAULT_INFLATION_RATE
            )
            goal_input = input("Savings goal ($; optional): ").strip()
            goal = float(goal_input) if goal_input else None
            schedule = calculate_schedule(
                starting_budget,
                years,
                monthly_investment,
                annual_interest_rate,
                inflation_rate,
            )
            goal_year = find_goal_year(schedule, goal) if goal is not None else None
        except ValueError as error:
            print(f"\n❌ Invalid input: {error} Please enter the values again.\n")
            continue
        break

    print("\n--------------------------------------------------")
    print("                Year-End Portfolio                ")
    print("--------------------------------------------------")
    for row in schedule[1:]:
        print(f"Year {row.year:2d}: ${row.nominal:,.2f}")

    print("\n--------------------------------------------------")
    print("                Investment Summary                ")
    print("--------------------------------------------------")
    final = schedule[-1]
    print(f"Total Principal Invested: ${final.principal:,.2f}")
    print(f"Total Interest Earned:   ${final.interest:,.2f}")
    print(f"Final Portfolio Value:   ${final.nominal:,.2f}")
    print(f"Final Real Value:        ${final.real:,.2f}")
    if goal is not None:
        if goal_year is None:
            print("Savings goal not reached within the investment horizon.")
        else:
            print(f"Savings goal reached in year {goal_year}.")
    print("--------------------------------------------------")
    print("✨ 'Compound interest is the eighth wonder of the world.")
    print("   He who understands it, earns it.' — Albert Einstein\n")

    show_budget_graph(
        starting_budget,
        years,
        [row.nominal for row in schedule[1:]],
    )


if __name__ == "__main__":
    main()