"""Present value of dated cash flows."""

from collections.abc import Iterable
from datetime import date


def present_value(amount: float, annual_rate: float, days: float) -> float:
    """Value today of ``amount`` received in ``days`` days, compounding yearly (actual/365)."""
    if annual_rate <= -1:
        raise ValueError("The annual rate must be above -100%.")
    return amount / (1 + annual_rate) ** (days / 365)


def net_present_value(
    cash_flows: Iterable[tuple[date, float]], annual_rate: float, start: date
) -> float:
    """Sum of present values on ``start``. Cash flows before that day are already settled
    and do not count."""
    return sum(
        present_value(amount, annual_rate, (day - start).days)
        for day, amount in cash_flows
        if day >= start
    )
