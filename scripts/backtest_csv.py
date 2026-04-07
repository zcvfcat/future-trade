import os
import sys

import pandas as pd
from dotenv import load_dotenv

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from data import load_foreigner_signals_csv, load_prices_csv  # noqa: E402
from strategy import VolatilityForeignerLongStrategy, run_backtest  # noqa: E402


def main() -> int:
    load_dotenv()

    prices_path = os.getenv("BT_PRICES_CSV", "data/prices.csv")
    signals_path = os.getenv("BT_SIGNALS_CSV", "data/foreigner_signals.csv")

    if not os.path.exists(prices_path):
        print(f"ERROR: 가격 CSV가 없습니다: {prices_path}")
        print("힌트: data/prices.example.csv 를 data/prices.csv 로 복사해서 시작하세요.")
        return 2

    if not os.path.exists(signals_path):
        print(f"ERROR: 외국인 시그널 CSV가 없습니다: {signals_path}")
        print("힌트: data/foreigner_signals.example.csv 를 data/foreigner_signals.csv 로 복사해서 시작하세요.")
        return 2

    prices = load_prices_csv(prices_path)
    foreigner = load_foreigner_signals_csv(signals_path)

    strat = VolatilityForeignerLongStrategy(
        atr_n=int(os.getenv("ATR_N", "14")),
        entry_k=float(os.getenv("ENTRY_K", "0.5")),
        stop_atr=float(os.getenv("STOP_ATR", "2.0")),
        take_atr=float(os.getenv("TAKE_ATR")) if os.getenv("TAKE_ATR") else None,
    )

    res = run_backtest(prices, foreigner, strat)
    print("SUMMARY")
    for k, v in res.summary.items():
        print(f"- {k}: {v:.6f}")

    out_path = os.getenv("BT_OUTPUT_CSV", "data/backtest_output.csv")
    res.curve.to_csv(out_path, index=False)
    print(f"Saved: {out_path}")

    tail = res.curve.tail(5)[["date", "close", "regime_long", "entry_signal", "position", "equity"]]
    with pd.option_context("display.width", 140, "display.max_columns", 20):
        print(tail)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

