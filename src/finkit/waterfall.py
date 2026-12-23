"""Who gets paid first when a pool of assets backs a bond."""

from collections.abc import Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class Period:
    number: int
    collected: float
    due: float
    paid: float

    @property
    def shortfall(self) -> float:
        return self.due - self.paid

    @property
    def equity(self) -> float:
        return self.collected - self.paid


def senior_bond_waterfall(
    collections: Sequence[float], principal: float, annual_coupon: float, periods_per_year: int = 4
) -> list[Period]:
    """Pay the bond first, then pass the rest to the equity holder.

    The bond pays its coupon every period and its principal with the last one. A shortfall is
    reported for its own period; it is neither carried forward nor covered by earlier surplus.
    """
    if not collections:
        raise ValueError("At least one collection is needed.")
    if periods_per_year < 1:
        raise ValueError("There must be at least one period per year.")
    coupon = principal * annual_coupon / periods_per_year
    periods = []
    for number, collected in enumerate(collections, 1):
        due = coupon + (principal if number == len(collections) else 0)
        periods.append(Period(number, collected, due, paid=min(due, max(collected, 0))))
    return periods
