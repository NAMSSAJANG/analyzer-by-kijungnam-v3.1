import math
from datetime import datetime

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st
import yfinance as yf

APP_NAME = "분석기 by kijungnam"
VERSION = "V3.1.1"
st.set_page_config(page_title=f"{APP_NAME} {VERSION}", page_icon="📈", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>
[data-testid="stHeader"]{background:transparent}
.block-container{max-width:1380px;padding-top:1.05rem;padding-bottom:4rem}
.hero{padding:1.25rem 1.4rem;border:1px solid #26354b;border-radius:20px;background:linear-gradient(135deg,#111c2d,#0b1220);margin-bottom:.85rem}
.hero h1{font-size:clamp(1.6rem,4.5vw,2.5rem);margin:0;color:#f8fafc}.hero p{color:#94a3b8;margin:.35rem 0 0}
.pill{display:inline-block;padding:.22rem .58rem;border-radius:99px;background:#123d32;color:#5ee6b1;font-size:.76rem;margin-bottom:.55rem}
.section-title{font-size:1.08rem;font-weight:760;color:#e2e8f0;margin:.55rem 0 .42rem}
.market-status{padding:1rem 1.1rem;border:1px solid #26354b;border-radius:16px;background:#0f172a;margin-bottom:.7rem;min-height:190px}
.status-score{font-size:2rem;font-weight:850}.status-label{font-size:1.05rem;font-weight:750}.muted{color:#94a3b8;font-size:.79rem}
.card{min-width:0;padding:.75rem;border:1px solid #26354b;border-radius:14px;background:#111827}
.card .name{color:#94a3b8;font-size:.78rem}.card .value{font-size:1.18rem;font-weight:780;margin:.18rem 0;white-space:nowrap;font-variant-numeric:tabular-nums}.up{color:#34d399}.down{color:#fb7185}.neutral{color:#fbbf24}
.market-panel{border:1px solid #26354b;border-radius:16px;background:#0f172a;padding:.75rem .85rem;min-height:250px}
.market-panel-title{font-size:1rem;font-weight:780;color:#f8fafc;margin-bottom:.35rem}
.market-row{display:grid;grid-template-columns:minmax(84px,1.2fr) minmax(82px,.9fr) minmax(70px,.75fr);gap:.45rem;align-items:center;padding:.5rem .1rem;border-bottom:1px solid rgba(148,163,184,.12)}
.market-row:last-child{border-bottom:none}.market-row .asset{color:#cbd5e1;font-size:.8rem;line-height:1.2}.market-row .price{font-size:.93rem;font-weight:760;color:#f8fafc;text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}.market-row .change{text-align:right;font-size:.78rem;white-space:nowrap;font-variant-numeric:tabular-nums}
.market-note{font-size:.7rem;color:#64748b;margin-top:.35rem}.market-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:.75rem;margin-top:.55rem}
.gauge-wrap{padding:.9rem 1rem;border:1px solid #26354b;border-radius:16px;background:#0f172a}
.gauge-head{display:flex;justify-content:space-between;align-items:end}.gauge-score{font-size:2.2rem;font-weight:850}.gauge-label{font-size:1.05rem;font-weight:760}
.gauge-track{height:14px;background:#26354b;border-radius:99px;overflow:hidden;margin:.65rem 0 .3rem}.gauge-fill{height:100%;border-radius:99px;background:linear-gradient(90deg,#fb7185,#fbbf24,#34d399)}
.explain{padding:.85rem 1rem;border-left:3px solid #38bdf8;background:#101a2b;border-radius:8px;color:#cbd5e1}
.briefing{padding:1rem 1.05rem;border:1px solid #2d405d;border-radius:14px;background:linear-gradient(135deg,#101a2b,#0e1726);line-height:1.65}
.pullback{padding:.9rem 1rem;border:1px solid #2c3d56;border-radius:14px;background:#111827}
div[data-testid="stTabs"] button{min-height:46px;white-space:nowrap}
@media(max-width:1100px){.market-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:760px){
.block-container{padding:.85rem .5rem 4rem}.hero{padding:1rem}.market-grid{grid-template-columns:1fr;gap:.5rem}.market-panel{min-height:auto}.market-row{grid-template-columns:minmax(88px,1.25fr) minmax(80px,.85fr) minmax(64px,.7fr)}.card{padding:.55rem}.card .value{font-size:.92rem}.card .name{font-size:.67rem}.status-score{font-size:1.55rem}.gauge-score{font-size:1.8rem}.stButton button{min-height:46px}
}
</style>
""", unsafe_allow_html=True)

MARKET_INDEX = {
    "S&P 500": "^GSPC", "Nasdaq 100": "^NDX", "반도체 SOX": "^SOX", "VIX": "^VIX"
}
TREASURIES = {"미국채 2년": "^UST2YR", "미국채 10년": "^TNX", "미국채 30년": "^TYX"}
COMMODITIES = {"금": "GC=F", "은": "SI=F", "WTI 원유": "CL=F", "천연가스": "NG=F", "구리": "HG=F"}
CREDIT = {"하이일드 HYG": "HYG", "투자등급 LQD": "LQD", "신흥국 EMB": "EMB"}
FX_CRYPTO = {"원/달러": "KRW=X", "달러지수": "DX-Y.NYB", "비트코인": "BTC-USD", "이더리움": "ETH-USD"}

STOCK_UNIVERSE = {
    "AAPL": "Apple", "MSFT": "Microsoft", "NVDA": "NVIDIA", "AMZN": "Amazon", "GOOGL": "Alphabet",
    "META": "Meta Platforms", "TSLA": "Tesla", "PLTR": "Palantir Technologies", "AMD": "Advanced Micro Devices",
    "AVGO": "Broadcom", "TSM": "Taiwan Semiconductor", "ASML": "ASML Holding", "NFLX": "Netflix",
    "COST": "Costco", "WMT": "Walmart", "JPM": "JPMorgan Chase", "XOM": "Exxon Mobil", "UNH": "UnitedHealth",
    "KO": "Coca-Cola", "PEP": "PepsiCo", "QQQ": "Invesco QQQ", "VOO": "Vanguard S&P 500 ETF",
    "SPY": "SPDR S&P 500 ETF", "JEPQ": "JPMorgan Nasdaq Equity Premium Income ETF", "JEPI": "JPMorgan Equity Premium Income ETF",
    "SCHD": "Schwab US Dividend Equity ETF", "TQQQ": "ProShares UltraPro QQQ", "QLD": "ProShares Ultra QQQ",
    "005930.KS": "삼성전자", "000660.KS": "SK하이닉스", "005380.KS": "현대차", "035420.KS": "NAVER",
    "035720.KS": "카카오", "051910.KS": "LG화학", "006400.KS": "삼성SDI", "207940.KS": "삼성바이오로직스"
}

@st.cache_data(ttl=300, show_spinner=False)
def market_history(mapping, period="3mo"):
    out = {}
    for name, symbol in mapping.items():
        try:
            h = yf.Ticker(symbol).history(period=period, auto_adjust=True)
            c = h["Close"].dropna()
            if len(c) >= 2:
                value = float(c.iloc[-1]); prev = float(c.iloc[-2]); change = (value / prev - 1) * 100
                out[name] = {"value": value, "change": change, "series": c.tail(25)}
            else:
                out[name] = {"value": None, "change": None, "series": pd.Series(dtype=float)}
        except Exception:
            out[name] = {"value": None, "change": None, "series": pd.Series(dtype=float)}
    return out

@st.cache_data(ttl=180, show_spinner=False)
def market_intraday(mapping):
    out = {}
    for name, symbol in mapping.items():
        series = pd.Series(dtype=float)
        value = change = day_high = day_low = None
        label = "1일 · 5분"
        try:
            h = yf.Ticker(symbol).history(period="1d", interval="5m", auto_adjust=True, prepost=False)
            c = h.get("Close", pd.Series(dtype=float)).dropna()
            if len(c) >= 2:
                series = c
                value = float(c.iloc[-1])
                prev_close = None
                try:
                    d = yf.Ticker(symbol).history(period="5d", interval="1d", auto_adjust=True)
                    dc = d.get("Close", pd.Series(dtype=float)).dropna()
                    if len(dc) >= 2:
                        prev_close = float(dc.iloc[-2])
                except Exception:
                    pass
                base = prev_close if prev_close not in (None, 0) else float(c.iloc[0])
                change = (value / base - 1) * 100
                day_high = float(h["High"].dropna().max()) if "High" in h else float(c.max())
                day_low = float(h["Low"].dropna().min()) if "Low" in h else float(c.min())
            else:
                raise ValueError("intraday unavailable")
        except Exception:
            label = "최근 5일 · 일봉"
            try:
                h = yf.Ticker(symbol).history(period="5d", interval="1d", auto_adjust=True)
                c = h.get("Close", pd.Series(dtype=float)).dropna()
                if len(c) >= 2:
                    series = c
                    value = float(c.iloc[-1]); prev = float(c.iloc[-2]); change = (value / prev - 1) * 100
                    day_high = float(h["High"].dropna().iloc[-1]) if "High" in h else value
                    day_low = float(h["Low"].dropna().iloc[-1]) if "Low" in h else value
            except Exception:
                pass
        out[name] = {"value": value, "change": change, "series": series.tail(78), "high": day_high, "low": day_low, "label": label}
    return out

@st.cache_data(ttl=600, show_spinner=False)
def stock_data(symbol):
    ticker = yf.Ticker(symbol)
    hist = ticker.history(period="2y", auto_adjust=True)
    if hist.empty:
        raise ValueError("가격 데이터를 찾을 수 없습니다. 티커 또는 종목명을 확인해 주세요.")
    try:
        info = ticker.info or {}
    except Exception:
        info = {}
    try:
        news = ticker.news or []
    except Exception:
        news = []
    for n in (5, 10, 20, 50, 200):
        hist[f"MA{n}"] = hist["Close"].rolling(n).mean()
    d = hist["Close"].diff(); gain = d.clip(lower=0).rolling(14).mean(); loss = -d.clip(upper=0).rolling(14).mean()
    hist["RSI"] = 100 - 100 / (1 + gain / loss.replace(0, np.nan))
    ema12 = hist["Close"].ewm(span=12, adjust=False).mean(); ema26 = hist["Close"].ewm(span=26, adjust=False).mean()
    hist["MACD"] = ema12 - ema26; hist["SIGNAL"] = hist["MACD"].ewm(span=9, adjust=False).mean()
    hist["VOL20"] = hist["Volume"].rolling(20).mean(); hist["STD20"] = hist["Close"].rolling(20).std()
    hist["BB_UP"] = hist["MA20"] + 2 * hist["STD20"]; hist["BB_LOW"] = hist["MA20"] - 2 * hist["STD20"]
    tr = pd.concat([(hist.High - hist.Low), (hist.High - hist.Close.shift()).abs(), (hist.Low - hist.Close.shift()).abs()], axis=1).max(axis=1)
    hist["ATR"] = tr.rolling(14).mean()
    return hist, info, news

def safe_num(v, default=None):
    try:
        v = float(v)
        return v if math.isfinite(v) else default
    except Exception:
        return default

def clamp(v): return float(np.clip(v, 0, 100))
def pct_return(s, days): return (float(s.iloc[-1] / s.iloc[-days] - 1) * 100) if len(s) >= days else 0.0
def smooth_score(value, scale): return clamp(50 + 45 * np.tanh(value / scale))
def level(s): return "강함" if s >= 80 else "양호" if s >= 65 else "중립" if s >= 45 else "약함" if s >= 30 else "매우 약함"

def fmt(v, kind="number"):
    if v is None or not math.isfinite(float(v)): return "—"
    if kind == "krw": return f"₩{v:,.2f}"
    if kind == "money": return f"${v:,.2f}"
    if kind == "crypto": return f"${v:,.0f}"
    if kind == "yield": return f"{v:.2f}%"
    return f"{v:,.2f}"

def market_temperature(index_data, treasury_data, credit_data, fx_data):
    parts=[]; positives=[]; risks=[]
    def chg(d,k): return d.get(k,{}).get("change")
    def val(d,k): return d.get(k,{}).get("value")
    for k in ("S&P 500","Nasdaq 100","반도체 SOX"):
        c=chg(index_data,k)
        if c is not None:
            parts.append(clamp(50+c*12)); (positives if c>=0 else risks).append(f"{k} {c:+.2f}%")
    vix=val(index_data,"VIX")
    if vix is not None:
        s=88 if vix<15 else 75 if vix<20 else 55 if vix<25 else 35 if vix<35 else 18
        parts.append(s); (positives if vix<20 else risks).append(f"VIX {vix:.1f}")
    hyg=chg(credit_data,"하이일드 HYG"); lqd=chg(credit_data,"투자등급 LQD")
    for name,c in (("HYG",hyg),("LQD",lqd)):
        if c is not None: parts.append(clamp(50+c*20)); (positives if c>=0 else risks).append(f"{name} {c:+.2f}%")
    dxy=chg(fx_data,"달러지수")
    if dxy is not None: parts.append(clamp(50-dxy*12)); (risks if dxy>0.3 else positives).append(f"DXY {dxy:+.2f}%")
    score=round(np.mean(parts)) if parts else 50
    label="RISK ON" if score>=68 else "NEUTRAL" if score>=45 else "RISK OFF"
    temp="🔥 HOT" if score>=78 else "🟢 WARM" if score>=62 else "🟡 NORMAL" if score>=45 else "❄️ COLD"
    return score,label,temp,positives[:4],risks[:4]

def support_resistance(hist):
    h=hist.tail(300).copy(); p=float(h.Close.iloc[-1]); atr=safe_num(h.ATR.iloc[-1],p*.025)
    candidates=[]; window=5; highs=h.High.to_numpy(); lows=h.Low.to_numpy(); vols=h.Volume.to_numpy(); avg=max(float(h.Volume.tail(20).mean()),1)
    for i in range(window,len(h)-window):
        recency=.55+.45*(i/len(h)); vw=min(max(vols[i]/avg,0),3)/3
        if highs[i]>=np.max(highs[i-window:i+window+1]): candidates.append((float(highs[i]),1.25*recency+.55*vw,"스윙 고점"))
        if lows[i]<=np.min(lows[i-window:i+window+1]): candidates.append((float(lows[i]),1.25*recency+.55*vw,"스윙 저점"))
    last=h.iloc[-1]
    for key,w in (("MA20",1.0),("MA50",1.15),("MA200",1.35)):
        v=safe_num(last.get(key))
        if v: candidates.append((v,w,key))
    tolerance=max(atr*.65,p*.006); clusters=[]
    for price,weight,reason in sorted(candidates):
        if clusters and abs(price-clusters[-1]["center"])<=tolerance:
            c=clusters[-1]; total=c["weight"]+weight; c["center"]=(c["center"]*c["weight"]+price*weight)/total; c["weight"]=total; c["reasons"].append(reason); c["touches"]+=1
        else: clusters.append({"center":price,"weight":weight,"reasons":[reason],"touches":1})
    zones=[]
    for c in clusters:
        band=max(atr*.28,c["center"]*.0035); strength=clamp(18+c["weight"]*11+c["touches"]*4)
        zones.append({"center":c["center"],"low":c["center"]-band,"high":c["center"]+band,"score":round(strength),"reasons":list(dict.fromkeys(c["reasons"]))[:4],"distance":(c["center"]/p-1)*100})
    return {
        "supports":sorted([z for z in zones if z["center"]<p],key=lambda z:z["center"],reverse=True)[:3],
        "resistances":sorted([z for z in zones if z["center"]>=p],key=lambda z:z["center"])[:3],
        "atr":atr,"atr_pct":atr/p*100
    }

def analyze(hist,info,zones):
    x=hist.iloc[-1]; p=float(x.Close); rsi=safe_num(x.RSI,50)
    ma50s=float(hist.MA50.iloc[-1]/hist.MA50.iloc[-21]-1) if pd.notna(hist.MA50.iloc[-21]) else 0
    ma200s=float(hist.MA200.iloc[-1]/hist.MA200.iloc[-21]-1) if pd.notna(hist.MA200.iloc[-21]) else 0
    long_parts=[smooth_score(p/x.MA200-1,.12),smooth_score(x.MA50/x.MA200-1,.08),smooth_score(ma50s,.05),smooth_score(ma200s,.025),smooth_score(pct_return(hist.Close,126)/100,.25)]
    long_score=float(np.average(long_parts,weights=[25,20,20,15,20]))
    ma20s=float(hist.MA20.iloc[-1]/hist.MA20.iloc[-11]-1) if pd.notna(hist.MA20.iloc[-11]) else 0
    short_parts=[smooth_score(p/x.MA20-1,.06),smooth_score(x.MA5/x.MA20-1,.04),smooth_score(ma20s,.045),smooth_score((x.MACD-x.SIGNAL)/p,.012),smooth_score(pct_return(hist.Close,20)/100,.12)]
    short_score=float(np.average(short_parts,weights=[25,15,20,20,20]))
    momentum=clamp(100-abs(rsi-58)*2); vol_ratio=safe_num(x.Volume/x.VOL20,1); volume=clamp(50+(vol_ratio-1)*35)
    atr_pct=safe_num(x.ATR/p,0.03)*100; volatility=clamp(90-atr_pct*8)
    technical=.35*long_score+.25*short_score+.20*momentum+.10*volume+.10*volatility
    roe=safe_num(info.get("returnOnEquity")); margin=safe_num(info.get("operatingMargins")); debt=safe_num(info.get("debtToEquity")); growth=safe_num(info.get("revenueGrowth")); pe=safe_num(info.get("forwardPE"))
    profitability=np.mean([50 if roe is None else clamp(50+roe*100),50 if margin is None else clamp(50+margin*120)])
    growth_score=50 if growth is None else clamp(50+growth*150); health=50 if debt is None else clamp(90-debt/2); valuation=50 if pe is None else clamp(100-pe*2) if pe>0 else 35
    fundamental=.30*profitability+.25*growth_score+.25*health+.20*valuation
    overall=.45*fundamental+.55*technical
    ma_gap=(p/x.MA20-1)*100
    support=zones["supports"][0] if zones["supports"] else None; resistance=zones["resistances"][0] if zones["resistances"] else None
    support_dist=abs(support["distance"]) if support else 10; trend_bonus=(long_score+short_score)/2
    pullback=clamp(78 - abs(ma_gap-1.5)*8 - max(rsi-65,0)*2.5 + (trend_bonus-50)*.45 + (volume-50)*.15 - max(atr_pct-5,0)*4 - min(support_dist,8)*2)
    buy_low=support["low"] if support else float(x.MA20)-zones["atr"]*.25; buy_high=support["high"] if support else float(x.MA20)+zones["atr"]*.25
    stop=(support["low"]-zones["atr"]*.7) if support else p-zones["atr"]*2
    target=resistance["center"] if resistance else p+zones["atr"]*3
    return {"overall":round(overall),"fundamental":round(fundamental),"technical":round(technical),"long":round(long_score),"short":round(short_score),"momentum":round(momentum),"volume":round(volume),"volatility":round(volatility),"rsi":rsi,"ma_gap":ma_gap,"vol_ratio":vol_ratio,"atr_pct":atr_pct,"pullback":round(pullback),"buy_low":buy_low,"buy_high":buy_high,"stop":stop,"target":target,"profitability":round(profitability),"growth":round(growth_score),"health":round(health),"valuation":round(valuation)}

def briefing(symbol,s,zones,temp_label):
    trend="상승 추세가 우세" if s["technical"]>=65 else "방향성이 혼조" if s["technical"]>=45 else "하락 압력이 우세"
    rsi_text="과열 구간" if s["rsi"]>=70 else "과매도 구간" if s["rsi"]<=30 else "중립 구간"
    pull="눌림목 조건이 양호" if s["pullback"]>=70 else "일부 조건만 충족" if s["pullback"]>=50 else "현재는 추격 또는 추세 훼손 위험"
    market="시장 환경은 위험선호 우위" if temp_label=="RISK ON" else "시장 환경은 중립" if temp_label=="NEUTRAL" else "시장 환경은 위험회피 우위"
    return [f"{symbol}은 현재 {trend}하며 RSI {s['rsi']:.1f}로 {rsi_text}입니다.",f"20일선 이격도는 {s['ma_gap']:+.2f}%이고, {pull}으로 평가됩니다.",f"{market}입니다. 관심 매수구간은 ${s['buy_low']:,.2f}~${s['buy_high']:,.2f}, 무효화 참고선은 ${s['stop']:,.2f}입니다."]

def news_summary(news):
    items=[]
    for n in news[:12]:
        content=n.get("content",n) if isinstance(n,dict) else {}
        title=content.get("title") or n.get("title") if isinstance(n,dict) else None
        provider=(content.get("provider") or {}).get("displayName") if isinstance(content,dict) else None
        url=((content.get("canonicalUrl") or {}).get("url") or (content.get("clickThroughUrl") or {}).get("url")) if isinstance(content,dict) else None
        if title: items.append({"title":title,"provider":provider or "News","url":url})
    return items[:3]

def resolve_symbol(query):
    q=query.strip()
    if not q: return "AAPL"
    uq=q.upper()
    if uq in STOCK_UNIVERSE: return uq
    for ticker,name in STOCK_UNIVERSE.items():
        if q.lower() in name.lower(): return ticker
    return uq

def mini_chart(name,record,reverse=False):
    series=record.get("series",pd.Series(dtype=float)); ch=record.get("change"); value=record.get("value")
    high=record.get("high"); low=record.get("low"); label=record.get("label","1일")
    fig=go.Figure()
    if not series.empty:
        x = series.index if hasattr(series,"index") else list(range(len(series)))
        fig.add_trace(go.Scatter(x=x,y=series,mode="lines",line=dict(width=2.35),fill="tozeroy",fillcolor="rgba(99,102,241,.08)",hovertemplate="%{x}<br>%{y:,.2f}<extra></extra>"))
    subtitle = "—" if ch is None else f"{ch:+.2f}%"
    range_text = "" if high is None or low is None else f"고 {high:,.2f} · 저 {low:,.2f}"
    fig.update_layout(height=172,margin=dict(l=8,r=8,t=52,b=12),template="plotly_dark",showlegend=False,
        title=dict(text=f"<b>{name}</b><br><span style='font-size:12px'>{fmt(value)} · {subtitle}</span><br><span style='font-size:10px;color:#94a3b8'>{label} · {range_text}</span>",x=.03,y=.96),
        xaxis=dict(visible=False,fixedrange=True),yaxis=dict(visible=False,fixedrange=True),paper_bgcolor="#111827",plot_bgcolor="#111827",hovermode="x unified")
    return fig

def market_panel(title,data,names,kind_map=None,extra_rows=None):
    rows=[]
    for name in names:
        r=data.get(name,{})
        v=r.get("value"); ch=r.get("change"); kind=(kind_map or {}).get(name,"number")
        css="up" if (ch or 0)>0 else "down" if (ch or 0)<0 else "neutral"
        change_text="N/A" if ch is None else f"{ch:+.2f}%"
        rows.append(f'<div class="market-row"><div class="asset">{name}</div><div class="price">{fmt(v,kind)}</div><div class="change {css}">{change_text}</div></div>')
    if extra_rows:
        rows.extend(extra_rows)
    return f'<div class="market-panel"><div class="market-panel-title">{title}</div>{"".join(rows)}</div>'

st.markdown(f'<section class="hero"><span class="pill">{VERSION} · MARKET FIRST</span><h1>{APP_NAME}</h1><p>시장 → 종목 → 진입구간을 한 화면에서 빠르게 읽는 반응형 투자 대시보드</p></section>',unsafe_allow_html=True)

with st.spinner("시장 환경을 불러오고 있습니다…"):
    idx=market_intraday(MARKET_INDEX); tsy=market_history(TREASURIES); cmd=market_history(COMMODITIES); crd=market_history(CREDIT); fx=market_history(FX_CRYPTO)
market_score,market_label,temp,market_pos,market_risk=market_temperature(idx,tsy,crd,fx)

st.markdown('<div class="section-title">시장 환경</div>',unsafe_allow_html=True)
a,b=st.columns([1,3])
with a:
    st.markdown(f'<div class="market-status"><div class="muted">Market Temperature</div><div class="status-score">{market_score}/100</div><div class="status-label">{temp} · {market_label}</div><div class="muted" style="margin-top:.55rem">긍정: {" · ".join(market_pos) or "뚜렷한 신호 없음"}<br>주의: {" · ".join(market_risk) or "뚜렷한 신호 없음"}</div></div>',unsafe_allow_html=True)
with b:
    cols=st.columns(4)
    for c,name in zip(cols,MARKET_INDEX):
        with c: st.plotly_chart(mini_chart(name,idx[name]),use_container_width=True,config={"displayModeBar":False})

spread=None
if tsy.get("미국채 10년",{}).get("value") is not None and tsy.get("미국채 2년",{}).get("value") is not None:
    spread=tsy["미국채 10년"]["value"]-tsy["미국채 2년"]["value"]
extra={"미국채 10년":f'<div class="muted">10Y-2Y {spread:+.2f}%p</div>' if spread is not None else ''}

spread_row=[]
if spread is not None:
    spread_row=[f'<div class="market-row"><div class="asset">10Y-2Y 스프레드</div><div class="price">{spread:+.2f}%p</div><div class="change neutral">곡선</div></div>']
kinds={"원/달러":"krw","비트코인":"crypto","이더리움":"crypto"}
market_html=(
    '<div class="market-grid">'+
    market_panel("미국채",tsy,list(TREASURIES),{k:"yield" for k in TREASURIES},spread_row)+
    market_panel("원자재",cmd,list(COMMODITIES),{k:"money" for k in COMMODITIES})+
    market_panel("신용시장",crd,list(CREDIT),{k:"money" for k in CREDIT})+
    market_panel("환율·가상자산",fx,list(FX_CRYPTO),kinds)+
    '</div>'
)
st.markdown(market_html,unsafe_allow_html=True)
st.caption("지수 차트는 미국 장중에는 5분 간격 1일 흐름을 우선 표시하며, 장중 데이터가 없으면 최근 5일 일봉으로 자동 전환됩니다.")

st.divider()
st.markdown('<div class="section-title">종목 검색</div>',unsafe_allow_html=True)
options=[f"{t} · {n}" for t,n in STOCK_UNIVERSE.items()]
sc1,sc2=st.columns([2,3])
with sc1:
    preset=st.selectbox("빠른 자동완성",options,index=options.index("AAPL · Apple"),help="티커 또는 회사명을 입력해 필터링할 수 있습니다.")
with sc2:
    query=st.text_input("직접 검색",value=st.session_state.get("query",""),placeholder="예: PLTR, Palantir, NVIDIA, 삼성전자")
selected=resolve_symbol(query) if query.strip() else preset.split(" · ")[0]
if st.button("분석하기",use_container_width=True): st.session_state.query=query or selected
symbol=resolve_symbol(st.session_state.get("query",selected))

try:
    with st.spinner("종목을 분석하고 있습니다…"):
        hist,info,news=stock_data(symbol); zones=support_resistance(hist); s=analyze(hist,info,zones)
    p=float(hist.Close.iloc[-1]); prev=float(hist.Close.iloc[-2]); change=(p/prev-1)*100
    signal="STRONG BUY" if s["overall"]>=82 else "BUY" if s["overall"]>=67 else "HOLD" if s["overall"]>=48 else "SELL"
    title=info.get("shortName") or STOCK_UNIVERSE.get(symbol) or symbol
    l,r=st.columns([3,2])
    with l:
        st.subheader(f"{title} · {symbol}")
        st.markdown(f"### {fmt(p,'money')} <span class={'up' if change>=0 else 'down'}>{change:+.2f}%</span>",unsafe_allow_html=True)
        st.caption(f"{info.get('exchange','')} · {datetime.now().strftime('%Y-%m-%d')} · 지연 데이터일 수 있음")
    with r:
        st.markdown(f'<div class="gauge-wrap"><div class="gauge-head"><div><div class="muted">COMPOSITE SCORE</div><div class="gauge-score">{s["overall"]}<span style="font-size:1rem;color:#94a3b8">/100</span></div></div><div class="gauge-label">{signal}</div></div><div class="gauge-track"><div class="gauge-fill" style="width:{s["overall"]}%"></div></div><div class="muted">펀더멘털 {s["fundamental"]} · 테크니컬 {s["technical"]} · 시장환경 {market_score}</div></div>',unsafe_allow_html=True)

    briefs=briefing(symbol,s,zones,market_label)
    st.markdown("#### AI 브리핑")
    st.markdown('<div class="briefing">'+'<br>'.join(f'• {x}' for x in briefs)+'</div>',unsafe_allow_html=True)

    tabs=st.tabs(["종합 분석","AI 눌림목","지지·저항 차트","뉴스 요약","재무·밸류","세부 차트"])
    with tabs[0]:
        cols=st.columns(5)
        for c,(name,val) in zip(cols,[("종합",s["overall"]),("펀더멘털",s["fundamental"]),("테크니컬",s["technical"]),("장기 추세",s["long"]),("단기 추세",s["short"])]): c.metric(name,f"{val}/100",level(val))
        c1,c2,c3=st.columns(3); c1.metric("RSI (14)",f"{s['rsi']:.1f}"); c2.metric("20일선 이격도",f"{s['ma_gap']:+.2f}%"); c3.metric("ATR 변동성",f"{s['atr_pct']:.2f}%")
        st.info("종합점수는 공개 데이터 기반 참고지표입니다. 실제 매수·매도 판단에는 실적 일정, 공시, 세금과 개인 위험한도를 함께 고려해야 합니다.")
    with tabs[1]:
        a,b=st.columns([1,2])
        with a:
            st.markdown(f'<div class="pullback"><div class="muted">AI 눌림목 점수</div><div class="gauge-score">{s["pullback"]}/100</div><div class="gauge-track"><div class="gauge-fill" style="width:{s["pullback"]}%"></div></div><b>{"양호한 눌림목" if s["pullback"]>=70 else "관찰 구간" if s["pullback"]>=50 else "추격·추세훼손 주의"}</b></div>',unsafe_allow_html=True)
        with b:
            m1,m2,m3,m4=st.columns(4); m1.metric("현재가",fmt(p,"money")); m2.metric("관심구간 하단",fmt(s["buy_low"],"money")); m3.metric("관심구간 상단",fmt(s["buy_high"],"money")); m4.metric("무효화 참고선",fmt(s["stop"],"money"))
            st.markdown(f'<div class="explain">RSI {s["rsi"]:.1f}, 20일선 이격도 {s["ma_gap"]:+.2f}%, 거래량비 {s["vol_ratio"]:.2f}배, ATR {s["atr_pct"]:.2f}%를 함께 반영했습니다. 목표 참고선은 다음 저항대 기준 {fmt(s["target"],"money")}입니다.</div>',unsafe_allow_html=True)
    with tabs[2]:
        view=hist.tail(180)
        fig=go.Figure()
        fig.add_trace(go.Candlestick(x=view.index,open=view.Open,high=view.High,low=view.Low,close=view.Close,name="Price"))
        fig.add_trace(go.Scatter(x=view.index,y=view.MA20,name="MA20",line=dict(width=1.6)))
        fig.add_trace(go.Scatter(x=view.index,y=view.MA50,name="MA50",line=dict(width=1.4)))
        fig.add_trace(go.Scatter(x=view.index,y=view.MA200,name="MA200",line=dict(width=1.2)))
        for i,z in enumerate(zones["supports"][:2]):
            fig.add_hrect(y0=z["low"],y1=z["high"],opacity=.16,line_width=0,annotation_text=f"지지 {i+1}",annotation_position="bottom right")
        for i,z in enumerate(zones["resistances"][:2]):
            fig.add_hrect(y0=z["low"],y1=z["high"],opacity=.13,line_width=0,annotation_text=f"저항 {i+1}",annotation_position="top right")
        fig.add_hline(y=p,line_dash="dot",annotation_text="현재가",annotation_position="top left")
        fig.add_hrect(y0=s["buy_low"],y1=s["buy_high"],opacity=.10,line_width=0,annotation_text="AI 관심 매수구간",annotation_position="bottom left")
        fig.add_hline(y=s["stop"],line_dash="dash",annotation_text="무효화 참고선",annotation_position="bottom left")
        fig.update_layout(height=620,template="plotly_dark",margin=dict(l=10,r=10,t=25,b=10),xaxis_rangeslider_visible=False,legend_orientation="h")
        st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})
        s1,s2=st.columns(2)
        with s1:
            st.markdown("##### 주요 지지")
            for z in zones["supports"]: st.write(f"• ${z['low']:,.2f}~${z['high']:,.2f} · 강도 {z['score']} · {', '.join(z['reasons'])}")
        with s2:
            st.markdown("##### 주요 저항")
            for z in zones["resistances"]: st.write(f"• ${z['low']:,.2f}~${z['high']:,.2f} · 강도 {z['score']} · {', '.join(z['reasons'])}")
    with tabs[3]:
        summaries=news_summary(news)
        if summaries:
            st.markdown("#### 오늘의 핵심 뉴스 3선")
            for i,n in enumerate(summaries,1):
                if n["url"]: st.markdown(f"**{i}. [{n['title']}]({n['url']})**  \n{n['provider']}")
                else: st.markdown(f"**{i}. {n['title']}**  \n{n['provider']}")
        else: st.info("뉴스 데이터를 불러오지 못했습니다.")
    with tabs[4]:
        vals=[("시가총액",info.get("marketCap")),("Forward P/E",info.get("forwardPE")),("P/S",info.get("priceToSalesTrailing12Months")),("ROE",info.get("returnOnEquity")),("영업이익률",info.get("operatingMargins")),("배당수익률",info.get("dividendYield"))]
        cols=st.columns(3)
        for i,(name,v) in enumerate(vals):
            if name in ("ROE","영업이익률","배당수익률"): text="—" if safe_num(v) is None else f"{float(v)*100:.2f}%"
            elif name=="시가총액": text="—" if safe_num(v) is None else f"${float(v)/1e9:,.2f}B"
            else: text="—" if safe_num(v) is None else f"{float(v):,.2f}"
            cols[i%3].metric(name,text)
        st.write(f"수익성 {s['profitability']}/100 · 성장성 {s['growth']}/100 · 재무건전성 {s['health']}/100 · 밸류에이션 {s['valuation']}/100")
    with tabs[5]:
        view=hist.tail(220)
        fig=make_subplots(rows=3,cols=1,shared_xaxes=True,row_heights=[.62,.19,.19],vertical_spacing=.04)
        fig.add_trace(go.Candlestick(x=view.index,open=view.Open,high=view.High,low=view.Low,close=view.Close,name="Price"),row=1,col=1)
        for key in ("MA20","MA50","MA200"): fig.add_trace(go.Scatter(x=view.index,y=view[key],name=key,line=dict(width=1.4)),row=1,col=1)
        fig.add_trace(go.Bar(x=view.index,y=view.Volume,name="Volume"),row=2,col=1)
        fig.add_trace(go.Scatter(x=view.index,y=view.RSI,name="RSI"),row=3,col=1)
        fig.add_hline(y=70,row=3,col=1,line_dash="dot"); fig.add_hline(y=30,row=3,col=1,line_dash="dot")
        fig.update_layout(height=760,template="plotly_dark",margin=dict(l=10,r=10,t=20,b=10),xaxis_rangeslider_visible=False,legend_orientation="h")
        st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})
except Exception as e:
    st.error(str(e))
    st.info("Yahoo Finance 데이터가 일시적으로 제한되었을 수 있습니다. 잠시 후 다시 시도하거나 정확한 티커를 입력해 주세요.")
