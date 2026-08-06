# 분석기 by kijungnam V3.1.3

V3의 설명 가능한 상세 분석을 그대로 유지하면서 시장 대시보드, 회사명 검색, AI 눌림목, 지지·저항 차트와 가독성 좋은 데스크톱 레이아웃을 통합한 Streamlit 웹앱입니다.

## 주요 기능

- 종합점수 해석 및 상세 산출근거
- 긍정요인·주의요인
- 장기·단기 추세점수와 계산근거
- 펀더멘털·테크니컬 세부점수
- 투자기간별 참고점수와 시장 대비 상대강도
- ATR 기반 지지·저항 구간, 강도, 근거 및 대응 시나리오
- AI 눌림목 점수, 관심구간, 무효화선, 목표 참고선
- 통합 차트에 지지·저항·관심구간 표시
- S&P 500, Nasdaq 100, SOX, VIX 장중 미니차트
- 미국채, 원자재, 신용시장, 환율·가상자산 패널
- 티커 및 회사명 검색 후보 선택
- 핵심 뉴스 3건 요약
- PC·태블릿·모바일 반응형 레이아웃

## 실행

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Streamlit Community Cloud

GitHub 저장소에 `app.py`, `requirements.txt`, `README.md`, `.streamlit/config.toml`을 올린 뒤 Main file path를 `app.py`로 선택합니다.

Yahoo Finance 공개 데이터 특성상 일부 시점에는 데이터 지연, 누락 또는 호출 제한이 발생할 수 있습니다. 모든 점수와 가격구간은 투자 권유가 아닌 참고자료입니다.
