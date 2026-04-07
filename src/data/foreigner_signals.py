from __future__ import annotations

from dataclasses import dataclass
from datetime import date

import pandas as pd


@dataclass(frozen=True)
class ForeignerSignal:
    asof: date
    futures_net_long: bool
    stocks_net_long: bool

    @property
    def regime_long(self) -> bool:
        return bool(self.futures_net_long and self.stocks_net_long)


def load_foreigner_signals_csv(path: str) -> pd.DataFrame:
    """
    CSV columns:
      - date: YYYY-MM-DD
      - futures_net: number (net long > 0)
      - stocks_net: number (net buy > 0)
    """
    df = pd.read_csv(path)
    if "date" not in df.columns:
        raise ValueError("signals csv must include 'date' column")

    df["date"] = pd.to_datetime(df["date"]).dt.date

    for col in ("futures_net", "stocks_net"):
        if col not in df.columns:
            raise ValueError(f"signals csv must include '{col}' column")
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["futures_net_long"] = df["futures_net"] > 0
    df["stocks_net_long"] = df["stocks_net"] > 0
    df["regime_long"] = df["futures_net_long"] & df["stocks_net_long"]

    df = df.sort_values("date").drop_duplicates("date", keep="last").reset_index(drop=True)
    return df[["date", "futures_net", "stocks_net", "futures_net_long", "stocks_net_long", "regime_long"]]

