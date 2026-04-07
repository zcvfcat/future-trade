import os
import sys

from dotenv import load_dotenv

# src/ 경로 추가 (간단 실행용)
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from kis import KisAuth, KisConfig  # noqa: E402


def main() -> int:
    load_dotenv()

    env = os.getenv("KIS_ENV", "PAPER").upper()
    app_key = os.getenv("KIS_APP_KEY") or ""
    app_secret = os.getenv("KIS_APP_SECRET") or ""

    if not app_key or not app_secret:
        print("ERROR: .env에 KIS_APP_KEY / KIS_APP_SECRET을 채워주세요.")
        return 2

    cfg = KisConfig(
        env=env,
        app_key=app_key,
        app_secret=app_secret,
        cano=os.getenv("KIS_CANO"),
        acnt_prdt_cd=os.getenv("KIS_ACNT_PRDT_CD"),
    )

    token = KisAuth(cfg).get_access_token()
    print("OK access_token:", token[:20] + "...")
    print("BASE_URL:", cfg.base_url)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
