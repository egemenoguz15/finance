"""Finance calculators for the command line."""

import argparse
import sys
from collections.abc import Callable
from datetime import date

from .cashflow import net_present_value, present_value
from .loans import equal_principal_schedule, flat_rate_installment
from .tokenization import TokenLedger
from .waterfall import senior_bond_waterfall


def percent(text: str) -> float:
    """Accept 30% or 0.30."""
    try:
        return float(text[:-1]) / 100 if text.endswith("%") else float(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not a rate such as 30% or 0.30") from None


def day(text: str) -> date:
    try:
        return date.fromisoformat(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not a date such as 2024-06-30") from None


def pair(convert: Callable, example: str) -> Callable:
    """Parser for LEFT=AMOUNT arguments."""
    def parse(text: str):
        left, found, amount = text.rpartition("=")
        try:
            if found:
                return convert(left), float(amount)
        except (ValueError, argparse.ArgumentTypeError):
            pass
        raise argparse.ArgumentTypeError(f"{text!r} does not look like {example}")
    return parse


def table(headers: list[str], rows: list[list]) -> str:
    text = [headers] + [[f"{c:,.2f}" if isinstance(c, float) else str(c) for c in row]
                        for row in rows]
    widths = [max(len(row[i]) for row in text) for i in range(len(headers))]
    lines = ["  ".join(c.rjust(w) for c, w in zip(row, widths, strict=True)) for row in text]
    return "\n".join([lines[0], "-" * len(lines[0]), *lines[1:]])


def npv(args) -> str:
    start = args.start or min(when for when, _ in args.flows)
    rows = [[when, amount, present_value(amount, args.rate, (when - start).days)]
            for when, amount in sorted(args.flows) if when >= start]
    total = net_present_value(args.flows, args.rate, start)
    return (f"{table(['Date', 'Amount', 'Value today'], rows)}\n\n"
            f"Net present value on {start}: {total:,.2f}")


def loan(args) -> str:
    if args.flat:
        payment = flat_rate_installment(args.amount, args.rate, args.months)
        return (f"Monthly payment: {payment:,.2f}\n"
                f"Total interest:  {payment * args.months - args.amount:,.2f}")
    plan = equal_principal_schedule(args.amount, args.rate, args.months)
    rows = [[p.month, p.principal, p.interest, p.total, p.balance] for p in plan]
    return (f"{table(['Month', 'Principal', 'Interest', 'Payment', 'Left to pay'], rows)}\n\n"
            f"Total interest: {sum(p.interest for p in plan):,.2f}")


def waterfall(args) -> str:
    periods = senior_bond_waterfall(args.collections, args.principal, args.coupon, args.per_year)
    rows = [[p.number, p.collected, p.paid, p.shortfall, p.equity] for p in periods]
    return (f"{table(['Period', 'Collected', 'To bond', 'Shortfall', 'To equity'], rows)}\n\n"
            f"Total to equity: {sum(p.equity for p in periods):,.2f}")


def budget(args) -> str:
    income, spending = (sum(amount for _, amount in items) for items in (args.income, args.expense))
    rows = [[name, amount] for name, amount in args.income]
    rows += [[name, -amount] for name, amount in args.expense]
    return f"{table(['Item', 'Amount'], rows)}\n\nLeft over: {income - spending:,.2f}"


def tokenize(args) -> str:
    ledger = TokenLedger()
    price = ledger.tokenize(args.asset, "owner", args.valuation, args.tokens)
    for buyer, amount in args.sell:
        if amount != int(amount):
            raise ValueError("Tokens cannot be split.")
        ledger.transfer(args.asset, "owner", buyer, int(amount))
    rows = [[name, f"{held:,}", held * price] for name, held in ledger.holders(args.asset).items()]
    return (f"One token is worth {price:,.2f}\n\n{table(['Holder', 'Tokens', 'Value'], rows)}\n\n"
            f"{len(ledger.blocks)} blocks, last hash {ledger.blocks[-1].hash[:16]}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="finkit", description=__doc__)
    commands = parser.add_subparsers(required=True, metavar="command")

    def add(name: str, run: Callable, text: str) -> argparse.ArgumentParser:
        command = commands.add_parser(name, help=text, description=text)
        command.set_defaults(run=run)
        return command

    p = add("npv", npv, "Net present value of dated cash flows.")
    p.add_argument("flows", nargs="+", metavar="DATE=AMOUNT",
                   type=pair(day, "2024-06-01=50000"))
    p.add_argument("--rate", type=percent, required=True, help="yearly discount rate, such as 30%%")
    p.add_argument("--start", type=day, help="valuation date (default: the first cash flow)")

    p = add("loan", loan, "Repayment plan with equal principal payments.")
    p.add_argument("amount", type=float)
    p.add_argument("--rate", type=percent, required=True, help="monthly interest, such as 2%%")
    p.add_argument("--months", type=int, required=True)
    p.add_argument("--flat", action="store_true",
                   help="charge interest on the full amount every month instead")

    p = add("waterfall", waterfall, "Split asset pool collections between a bond and equity.")
    p.add_argument("collections", nargs="+", type=float)
    p.add_argument("--principal", type=float, required=True)
    p.add_argument("--coupon", type=percent, required=True, help="yearly coupon, such as 10%%")
    p.add_argument("--per-year", type=int, default=4, help="payments per year (default: 4)")

    p = add("budget", budget, "Income minus spending.")
    for name in ("income", "expense"):
        p.add_argument(f"--{name}", nargs="+", default=[], metavar="NAME=AMOUNT",
                       type=pair(str, "rent=1200"))

    p = add("tokenize", tokenize, "Split an asset into tokens and sell some of them.")
    p.add_argument("asset")
    p.add_argument("--valuation", type=float, required=True)
    p.add_argument("--tokens", type=int, required=True)
    p.add_argument("--sell", nargs="+", default=[], metavar="BUYER=TOKENS",
                   type=pair(str, "alice=50"))
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        print(args.run(args))
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0
