# 분석기 by kijungnam V3.1

V3의 반응형 디자인을 유지하면서 시장환경 대시보드와 종목 분석 표현을 강화한 Streamlit 웹앱입니다.

## V3.1 주요 변경

- S&P 500, Nasdaq 100, SOX, VIX 미니 차트를 한 줄로 배치
- 미국채, 원자재, 신용시장, 환율·가상자산을 접지 않고 상시 표시
- Market Temperature 및 Risk On / Neutral / Risk Off 점수
- 종합점수 게이지 바
- 차트 위 지지·저항 구간, 관심 매수구간, 무효화 참고선 표시
- 규칙 기반 AI 브리핑
- RSI, 이동평균 이격도, 거래량, ATR, 지지구간을 결합한 AI 눌림목 점수
- 티커 및 회사명 검색용 자동완성 선택창
- 핵심 뉴스 3선

## 실행

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Streamlit Cloud 배포

GitHub 저장소에 파일을 올린 뒤 Streamlit Community Cloud에서 `app.py`를 지정해 배포합니다.
기존 앱 저장소에 덮어쓰면 같은 URL이 자동 업데이트될 수 있으므로, V3를 보존하려면 새 저장소 또는 새 브랜치를 권장합니다.

> 공개 데이터 기반 참고용 분석이며 투자 권유가 아닙니다. Yahoo Finance 데이터는 지연·누락·호출 제한이 발생할 수 있습니다.
