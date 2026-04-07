from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

import requests


@dataclass(frozen=True)
class KisHttpResponse:
    status_code: int
    headers: dict[str, str]
    body: Any


def request_json(
    *,
    method: str,
    url: str,
    headers: dict[str, str] | None = None,
    params: dict[str, Any] | None = None,
    json_body: dict[str, Any] | None = None,
    timeout_s: int = 15,
) -> KisHttpResponse:
    r = requests.request(
        method=method.upper(),
        url=url,
        headers=headers,
        params=params,
        json=json_body,
        timeout=timeout_s,
    )

    content_type = (r.headers.get("content-type") or "").lower()
    if "application/json" in content_type:
        body: Any = r.json()
    else:
        # 일부 에러 응답은 text로 오는 경우가 있어 보존
        text = r.text
        try:
            body = json.loads(text)
        except Exception:
            body = text

    return KisHttpResponse(
        status_code=r.status_code,
        headers={k.lower(): v for k, v in r.headers.items()},
        body=body,
    )


def raise_for_status(resp: KisHttpResponse) -> None:
    if 200 <= resp.status_code < 300:
        return
    raise RuntimeError(f"HTTP {resp.status_code}: {resp.body}")

