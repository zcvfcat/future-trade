from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class KisConfig:
    env: str  # "PAPER" | "REAL"
    app_key: str
    app_secret: str
    cano: str | None = None
    acnt_prdt_cd: str | None = None

    @property
    def base_url(self) -> str:
        e = (self.env or "").upper()
        if e == "REAL":
            return "https://openapi.koreainvestment.com:9443"
        # 모의투자(VTS)
        return "https://openapivts.koreainvestment.com:29443"

