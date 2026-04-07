from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


def _atr(df: pd.DataFrame, n: int) -> pd.Series:
    high = df["high"]
    low = df["low"]
    close = df["close"]
    prev_close = close.shift(1)
    tr = pd.concat(
        [
            (high - low).abs(),
            (high - prev_close).abs(),
            (low - prev_close).abs(),
        ],
        axis=1,
    ).max(axis=1)
    return tr.rolling(n, min_periods=n).mean()


@dataclass(frozen=True)
class VolatilityForeignerLongStrategy:
    atr_n: int = 14
    entry_k: float = 0.5
    stop_atr: float = 2.0
    take_atr: float | None = None

    def generate_signals(self, prices: pd.DataFrame, foreigner: pd.DataFrame) -> pd.DataFrame:
        """
        Long-only.
        Regime filter: regime_long == True (외국인 선물 롱 & 현물 롱)
        Entry: close > open + k * ATR
        Exit: regime off OR stop (close < entry_price - stop_atr*ATR)
        """
        p = prices.copy()
        f = foreigner.copy()

        if "date" not in p.columns or "date" not in f.columns:
            raise ValueError("prices/signals must include 'date'")

        p = p.sort_values("date").reset_index(drop=True)
        f = f.sort_values("date").reset_index(drop=True)
        df = p.merge(f[["date", "regime_long"]], on="date", how="left")
        df["regime_long"] = df["regime_long"].fillna(False).astype(bool)

        df["atr"] = _atr(df, self.atr_n)
        df["entry_level"] = df["open"] + self.entry_k * df["atr"]
        df["entry_signal"] = df["regime_long"] & df["atr"].notna() & (df["close"] > df["entry_level"])

        pos = []
        entry_price = None
        for i, row in df.iterrows():
            if entry_price is None:
                if bool(row["entry_signal"]):
                    entry_price = float(row["close"])
                    pos.append(1)
                else:
                    pos.append(0)
            else:
                atr = row["atr"]
                if not bool(row["regime_long"]):
                    entry_price = None
                    pos.append(0)
                    continue

                if pd.notna(atr):
                    stop_level = entry_price - float(self.stop_atr) * float(atr)
                    if float(row["close"]) < stop_level:
                        entry_price = None
                        pos.append(0)
                        continue

                    if self.take_atr is not None:
                        take_level = entry_price + float(self.take_atr) * float(atr)
                        if float(row["close"]) > take_level:
                            entry_price = None
                            pos.append(0)
                            continue

                pos.append(1)

        df["position"] = pos
        df["ret"] = df["close"].pct_change().fillna(0.0)
        df["strategy_ret"] = df["position"].shift(1).fillna(0.0) * df["ret"]
        df["equity"] = (1.0 + df["strategy_ret"]).cumprod()
        return df


@dataclass(frozen=True)
class BacktestResult:
    summary: dict[str, float]
    curve: pd.DataFrame


def run_backtest(prices: pd.DataFrame, foreigner: pd.DataFrame, strat: VolatilityForeignerLongStrategy) -> BacktestResult:
    curve = strat.generate_signals(prices, foreigner)
    total_return = float(curve["equity"].iloc[-1] - 1.0) if len(curve) else 0.0
    daily = curve["strategy_ret"]
    vol = float(daily.std() * (252**0.5)) if len(curve) > 2 else 0.0
    sharpe = float((daily.mean() / daily.std()) * (252**0.5)) if daily.std() and len(curve) > 2 else 0.0
    dd = (curve["equity"] / curve["equity"].cummax() - 1.0).min() if len(curve) else 0.0

    return BacktestResult(
        summary={
            "total_return": total_return,
            "ann_vol": vol,
            "sharpe": sharpe,
            "max_drawdown": float(dd),
        },
        curve=curve,
    )

