# 분석기 by kijungnam V3.1.1

V3의 반응형 디자인을 유지하면서 시장환경 대시보드와 종목 분석 표현을 강화한 Streamlit 웹앱입니다.

## V3.1.1 주요 변경

- S&P 500, Nasdaq 100, SOX, VIX를 미국 장중 1일·5분 차트로 표시하고, 데이터가 없으면 최근 5일 일봉으로 자동 전환
- 미국채, 원자재, 신용시장, 환율·가상자산을 PC에서는 4개 가로 패널, 태블릿에서는 2열, 모바일에서는 1열로 표시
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


### 레이아웃 개선

- 가격과 단위에 `white-space: nowrap`을 적용해 금·환율·가상자산 숫자가 두 줄로 갈라지지 않도록 수정
- 자산별 독립 세로 카드 대신 한 패널 안의 정렬된 행 구조로 변경
- 숫자에 고정폭 숫자 렌더링을 적용해 자릿수 정렬 개선
- 데이터 누락 시 세로로 깨지는 `데이터 없음` 대신 `N/A`로 표시
