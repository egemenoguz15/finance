"""Can a linear model guess tomorrow's closing price from simple indicators?

Trains on the first 80% of the days and tests on the last 20%. The comparison that matters is
the naive guess that tomorrow's price equals today's.
"""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import yfinance as yf
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error

FEATURES = ["MA20", "RSI", "Volume"]


def add_features(prices: pd.DataFrame) -> pd.DataFrame:
    data = prices[["Close", "Volume"]].copy()
    data["MA20"] = data["Close"].rolling(20).mean()
    change = data["Close"].diff()
    gain = change.clip(lower=0).rolling(14).mean()
    loss = -change.clip(upper=0).rolling(14).mean()
    data["RSI"] = 100 - 100 / (1 + gain / loss)
    data["Target"] = data["Close"].shift(-1)
    return data.dropna()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ticker", default="MA")
    parser.add_argument("--start", default="2018-01-01")
    parser.add_argument("--end", default="2024-01-01")
    parser.add_argument("--chart", type=Path, default=Path("next_day_price.png"))
    args = parser.parse_args()

    prices = yf.download(args.ticker, start=args.start, end=args.end, auto_adjust=True,
                         progress=False, multi_level_index=False)
    if prices.empty:
        raise SystemExit(f"No prices found for {args.ticker}.")

    data = add_features(prices)
    split = int(len(data) * 0.8)
    train, test = data.iloc[:split], data.iloc[split:]
    model = LinearRegression().fit(train[FEATURES], train["Target"])
    guess = pd.Series(model.predict(test[FEATURES]), index=test.index)

    print(f"{args.ticker}: trained on {len(train)} days, tested on {len(test)}")
    print(f"Average error, model:             {mean_absolute_error(test['Target'], guess):.2f}")
    print(f"Average error, same as today:     "
          f"{mean_absolute_error(test['Target'], test['Close']):.2f}")

    plt.rcParams.update({"font.family": "sans-serif", "axes.spines.top": False,
                         "axes.spines.right": False, "axes.spines.left": False})
    fig, ax = plt.subplots(figsize=(10, 4.6), layout="constrained")
    ax.plot(test.index, test["Target"], color="#257de0", linewidth=2, label="Actual price")
    ax.plot(test.index, guess, color="#f47230", linewidth=2, label="Model")
    ax.set_title(f"{args.ticker}: next-day price on days the model never saw", loc="left",
                 fontweight="bold")
    ax.set_ylabel("US dollars", color="#666666")
    ax.grid(axis="y", color="#e7e7e7")
    ax.tick_params(colors="#666666", left=False)
    ax.legend(frameon=False)
    fig.savefig(args.chart, dpi=150)
    print(f"Chart saved to {args.chart}")


if __name__ == "__main__":
    main()
