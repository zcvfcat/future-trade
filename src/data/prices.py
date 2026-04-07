from __future__ import annotations

import pandas as pd


def load_prices_csv(path: str) -> pd.DataFrame:
    """
    CSV columns:
      - date: YYYY-MM-DD
      - open, high, low, close: numbers
    Optional:
      - volume
    """
    df = pd.read_csv(path)
    if "date" not in df.columns:
        raise ValueError("prices csv must include 'date' column")
    df["date"] = pd.to_datetime(df["date"]).dt.date

    for col in ("open", "high", "low", "close"):
        if col not in df.columns:
            raise ValueError(f"prices csv must include '{col}' column")
        df[col] = pd.to_numeric(df[col], errors="coerce")

    if "volume" in df.columns:
        df["volume"] = pd.to_numeric(df["volume"], errors="coerce")

    df = df.sort_values("date").drop_duplicates("date", keep="last").reset_index(drop=True)
    return df

