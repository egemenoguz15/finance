"""Loan repayment calculations."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Installment:
    month: int
    principal: float
    interest: float
    balance: float

    @property
    def total(self) -> float:
        return self.principal + self.interest


def _check(principal: float, months: int) -> None:
    if principal <= 0:
        raise ValueError("The loan amount must be positive.")
    if months < 1:
        raise ValueError("The loan needs at least one month.")


def equal_principal_schedule(
    principal: float, monthly_rate: float, months: int
) -> list[Installment]:
    """Repay the same principal every month, plus interest on what is still owed."""
    _check(principal, months)
    share = principal / months
    return [
        Installment(
            month=month,
            principal=share,
            interest=(principal - share * (month - 1)) * monthly_rate,
            balance=principal - share * month if month < months else 0.0,
        )
        for month in range(1, months + 1)
    ]


def flat_rate_installment(principal: float, monthly_rate: float, months: int) -> float:
    """Monthly payment when interest is charged on the full amount for the whole term."""
    _check(principal, months)
    return principal * (1 + monthly_rate * months) / months
