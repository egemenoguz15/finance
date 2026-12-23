# finkit

Small finance calculators for the command line: net present value, loan plans, bond waterfalls, a simple budget and a toy ledger for tokenised assets. Plain Python with no dependencies.

```console
$ finkit npv --rate 30% 2024-01-01=-20000 2024-02-01=10000 2024-06-01=50000 2025-01-01=100000
      Date      Amount  Value today
-----------------------------------
2024-01-01  -20,000.00   -20,000.00
2024-02-01   10,000.00     9,779.63
2024-06-01   50,000.00    44,824.93
2025-01-01  100,000.00    76,867.80

Net present value on 2024-01-01: 111,472.37
```

## Setup

Needs Python 3.11 or newer.

```bash
git clone https://github.com/egemenoguz15/finance.git
cd finance
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e .
```

## Commands

| Command | What it answers | Example |
|---|---|---|
| `npv` | What are these future payments worth today? | `finkit npv --rate 30% 2024-06-01=50000` |
| `loan` | What do I pay each month? | `finkit loan 12000 --rate 2% --months 3` |
| `waterfall` | What is left for equity after the bond is paid? | `finkit waterfall 1200 1200 1200 11200 --principal 10000 --coupon 10%` |
| `budget` | What is left over? | `finkit budget --income salary=5000 --expense rent=1500 food=700` |
| `tokenize` | What is one token of this asset worth, and who holds them? | `finkit tokenize DEPOT --valuation 10000000 --tokens 10000 --sell alice=50` |

Rates can be written as `30%` or `0.30`. The loan rate is monthly; the others are yearly. Run `finkit <command> --help` for all options.

**How the numbers are calculated**

- Present values use real calendar days and a 365-day year, compounded yearly.
- `loan` repays equal principal each month, so payments fall over time. With `--flat`, interest is charged on the full amount every month, which costs more.
- `waterfall` does not carry a shortfall into the next period.

## Example: can indicators predict tomorrow's price?

[`examples/next_day_price.py`](examples/next_day_price.py) trains a linear regression on a moving average, RSI and volume. It then compares the model with the simplest possible guess: tomorrow's price equals today's.

For Mastercard (MA), trained on 1,191 days and tested on the next 298:

| | Average error |
|---|---:|
| Model | $4.99 |
| Same as today | $3.28 |

**The model loses.** Its line follows the real price closely, which looks convincing until it is compared with the simple guess.

![Actual and predicted next-day prices of MA on the test days](docs/next_day_price.png)

```bash
pip install -e ".[model]"
python examples/next_day_price.py --ticker MA
```

## Tests

```bash
pip install pytest ruff
pytest
ruff check .
```

## Türkçe özet

Bugünkü değer, kredi ödeme planı, tahvil nakit akışı, bütçe ve varlık tokenlaştırma için küçük komut satırı hesaplayıcıları. Ek olarak, basit göstergelerle ertesi günün hisse fiyatını tahmin etmeyi deneyen bir örnek var; sonuç, modelin "yarın bugünle aynı kalır" tahmininden daha kötü olduğu.

*For learning, not financial advice.*
