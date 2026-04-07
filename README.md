## KIS(한국투자증권) 알고리즘 트레이드 환경

이 폴더는 한국투자증권 KIS Developers API를 사용해 **토큰 발급 → API 호출 스모크 테스트**까지 바로 할 수 있는 최소 구성입니다.

### 준비물
- KIS Developers에서 발급받은 **App Key / App Secret**
- (모의투자 사용 시) 모의투자 신청/활성화
- 계좌번호(예: `12345678-01` → 앞 8자리 `CANO`, 뒤 2자리 `ACNT_PRDT_CD`)

### 빠른 시작(macOS)
가상환경 생성 및 패키지 설치:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -U pip
pip install -r requirements.txt
```

환경변수 파일 준비:

```bash
cp .env.example .env
```

`.env`에 값을 채운 뒤 스모크 테스트:

```bash
python scripts/smoke_test.py
```

### 파일 구조
- `scripts/smoke_test.py`: 토큰 발급 및 기본 호출 테스트
- `scripts/backtest_csv.py`: CSV 기반(가격/외국인) 변동성 전략 백테스트
- `src/kis/`: KIS API 호출 유틸(토큰/HTTP)
- `src/strategy/`: 전략(외국인 롱 필터 + ATR 변동성)
- `src/data/`: CSV 로더(가격/외국인 시그널)

### 주의
- `.env`는 비밀키가 들어가므로 **커밋 금지**입니다.

### 전략(요청 반영)
- **레짐 필터**: 외국인 **선물 포지션 롱**(net > 0) AND 외국인 **현물(주식) 롱**(net > 0)
- **진입(롱)**: `close > open + k * ATR(n)`
- **청산**: 레짐 해제 또는 `close < entry_price - stop_atr * ATR(n)`

### 백테스트 빠른 실행
예시 파일 복사:

```bash
cp data/prices.example.csv data/prices.csv
cp data/foreigner_signals.example.csv data/foreigner_signals.csv
```

실행:

```bash
source .venv/bin/activate
python scripts/backtest_csv.py
```
