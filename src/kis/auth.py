from __future__ import annotations

from dataclasses import dataclass

from .config import KisConfig
from .http import raise_for_status, request_json


@dataclass
class KisAuth:
    config: KisConfig

    def get_access_token(self) -> str:
        # KIS는 client_credentials 토큰 발급 엔드포인트를 사용합니다.
        url = f"{self.config.base_url}/oauth2/tokenP"
        resp = request_json(
            method="POST",
            url=url,
            json_body={
                "grant_type": "client_credentials",
                "appkey": self.config.app_key,
                "appsecret": self.config.app_secret,
            },
        )
        raise_for_status(resp)
        token = resp.body.get("access_token") if isinstance(resp.body, dict) else None
        if not token:
            raise RuntimeError(f"토큰 응답 형식이 예상과 다릅니다: {resp.body}")
        return token

