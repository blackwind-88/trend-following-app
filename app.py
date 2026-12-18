import html as html_lib
import io
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
import requests
import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

st.set_page_config(
    page_title="추세추종 실전 매매 시스템 Pro",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =========================================================
# 0. 고가시성 커스텀 CSS (큰 목차 · 선명한 카드 · 겹침 없는 여백)
# =========================================================
st.markdown("""
<style>
  .block-container {
    padding-top: 1.4rem !important;
    padding-bottom: 3rem !important;
    max-width: 1380px;
  }

  /* 상단 메인 배너 */
  .hero-banner {
    background: linear-gradient(135deg, #0F2942 0%, #1E4068 100%);
    color: #FFFFFF;
    padding: 20px 26px;
    border-radius: 14px;
    margin-bottom: 18px;
    box-shadow: 0 4px 14px rgba(15, 41, 66, 0.14);
  }
  .hero-banner h1 {
    margin: 0 0 6px 0;
    font-size: 1.75rem !important;
    font-weight: 800 !important;
    color: #FFFFFF !important;
    letter-spacing: -0.4px;
  }
  .hero-banner p {
    margin: 0;
    font-size: 0.98rem;
    color: #CBD5E1;
  }

  /* 통일된 번호 목차 헤더 (1 ~ 4) */
  .section-bar {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 12px;
    background: #F1F5F9;
    border-left: 6px solid #0F2942;
    padding: 12px 18px;
    border-radius: 0 10px 10px 0;
    margin: 18px 0 14px 0;
  }
  .section-num {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 34px;
    height: 34px;
    border-radius: 9px;
    background: #0F2942;
    color: #FFFFFF;
    font-size: 1.15rem;
    font-weight: 800;
    flex-shrink: 0;
  }
  .section-title {
    font-size: 1.32rem;
    font-weight: 800;
    color: #0F2942;
    margin: 0;
    line-height: 1.3;
  }
  .section-sub {
    font-size: 0.9rem;
    color: #475569;
    margin-left: auto;
  }

  /* 지수 진단 카드 */
  .mkt-card {
    background: #FFFFFF;
    border: 1.5px solid #CBD5E1;
    border-radius: 12px;
    padding: 16px 20px;
    margin-bottom: 10px;
    box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
  }
  .mkt-card-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 8px;
  }
  .mkt-name {
    font-size: 1.35rem;
    font-weight: 800;
    color: #0F2942;
  }
  .mkt-badge {
    padding: 5px 12px;
    border-radius: 999px;
    font-size: 0.92rem;
    font-weight: 700;
  }
  .badge-green  { background: #DCFCE7; color: #166534; }
  .badge-yellow { background: #FEF9C3; color: #854D0E; }
  .badge-orange { background: #FFEDD5; color: #9A3412; }
  .badge-red    { background: #FEE2E2; color: #991B1B; }

  .mkt-meta {
    font-size: 0.88rem;
    color: #475569;
    margin-bottom: 12px;
  }
  .mkt-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 10px;
    margin-bottom: 12px;
  }
  .mkt-stat {
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: 10px 12px;
  }
  .mkt-stat-lbl {
    font-size: 0.82rem;
    color: #64748B;
    font-weight: 600;
    margin-bottom: 4px;
  }
  .mkt-stat-val {
    font-size: 1.26rem;
    font-weight: 800;
    color: #0F172A;
    line-height: 1.25;
  }
  .mkt-stat-sub {
    font-size: 0.82rem;
    color: #334155;
    margin-top: 4px;
    font-weight: 600;
  }
  .mkt-ftd {
    background: #EFF6FF;
    border: 1px solid #BFDBFE;
    color: #1E3A8A;
    padding: 9px 12px;
    border-radius: 8px;
    font-size: 0.9rem;
    font-weight: 600;
  }

  /* 메인 메뉴 네비게이션 버튼 가시성 강화 */
  div[data-testid="stHorizontalBlock"] button[kind="primary"] {
    background-color: #0F2942 !important;
    border: 2px solid #0F2942 !important;
    color: #FFFFFF !important;
    font-size: 1.05rem !important;
    font-weight: 800 !important;
    min-height: 56px !important;
    border-radius: 10px !important;
  }
  div[data-testid="stHorizontalBlock"] button[kind="secondary"] {
    background-color: #FFFFFF !important;
    border: 2px solid #CBD5E1 !important;
    color: #1E293B !important;
    font-size: 1.02rem !important;
    font-weight: 700 !important;
    min-height: 56px !important;
    border-radius: 10px !important;
  }
  div[data-testid="stHorizontalBlock"] button[kind="secondary"]:hover {
    border-color: #0D9488 !important;
    color: #0D9488 !important;
    background-color: #F0FDFA !important;
  }

  /* Streamlit 탭 글자 확대 */
  button[data-baseweb="tab"] p {
    font-size: 1.05rem !important;
    font-weight: 700 !important;
  }

  /* KPI 카드 가독성 강화 */
  div[data-testid="stMetric"] {
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
    padding: 12px 14px;
  }
  div[data-testid="stMetricLabel"] p {
    font-size: 0.9rem !important;
    font-weight: 700 !important;
    color: #475569 !important;
  }
  div[data-testid="stMetricValue"] {
    font-size: 1.48rem !important;
    font-weight: 800 !important;
    color: #0F2942 !important;
  }
</style>
""", unsafe_allow_html=True)

HTTP_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
    )
}

BUILTIN_ALIASES = {
    "네이버": ("035420", "NAVER", "KOSPI"),
    "NAVER": ("035420", "NAVER", "KOSPI"),
    "삼성전자": ("005930", "삼성전자", "KOSPI"),
    "삼전": ("005930", "삼성전자", "KOSPI"),
    "SK하이닉스": ("000660", "SK하이닉스", "KOSPI"),
    "하이닉스": ("000660", "SK하이닉스", "KOSPI"),
    "카카오": ("035720", "카카오", "KOSPI"),
    "현대차": ("005380", "현대차", "KOSPI"),
    "현대자동차": ("005380", "현대차", "KOSPI"),
    "기아": ("000270", "기아", "KOSPI"),
    "한화에어로스페이스": ("012450", "한화에어로스페이스", "KOSPI"),
    "한화에어로": ("012450", "한화에어로스페이스", "KOSPI"),
    "HD현대일렉트릭": ("267260", "HD현대일렉트릭", "KOSPI"),
    "현대일렉트릭": ("267260", "HD현대일렉트릭", "KOSPI"),
    "HD현대중공업": ("329180", "HD현대중공업", "KOSPI"),
    "HD한국조선해양": ("009540", "HD한국조선해양", "KOSPI"),
    "한화오션": ("042660", "한화오션", "KOSPI"),
    "현대로템": ("064350", "현대로템", "KOSPI"),
    "LIG넥스원": ("079550", "LIG넥스원", "KOSPI"),
    "삼성바이오로직스": ("207940", "삼성바이오로직스", "KOSPI"),
    "셀트리온": ("068270", "셀트리온", "KOSPI"),
    "LG에너지솔루션": ("373220", "LG에너지솔루션", "KOSPI"),
    "포스코홀딩스": ("005490", "POSCO홀딩스", "KOSPI"),
    "POSCO홀딩스": ("005490", "POSCO홀딩스", "KOSPI"),
    "두산에너빌리티": ("034020", "두산에너빌리티", "KOSPI"),
    "효성중공업": ("298040", "효성중공업", "KOSPI"),
    "LS ELECTRIC": ("010120", "LS ELECTRIC", "KOSPI"),
    "한미반도체": ("042700", "한미반도체", "KOSPI"),
    "크래프톤": ("259960", "크래프톤", "KOSPI"),
    "알테오젠": ("196170", "알테오젠", "KOSDAQ"),
    "에코프로비엠": ("247540", "에코프로비엠", "KOSDAQ"),
    "에코프로": ("086520", "에코프로", "KOSDAQ"),
    "레인보우로보틱스": ("277810", "레인보우로보틱스", "KOSDAQ"),
    "HLB": ("028300", "HLB", "KOSDAQ"),
    "리가켐바이오": ("141080", "리가켐바이오", "KOSDAQ"),
    "삼천당제약": ("000250", "삼천당제약", "KOSDAQ"),
    "리노공업": ("058470", "리노공업", "KOSDAQ"),
    "HPSP": ("403870", "HPSP", "KOSDAQ"),
    "클래시스": ("214150", "클래시스", "KOSDAQ"),
    "파마리서치": ("214450", "파마리서치", "KOSDAQ"),
    "엔비디아": ("NVDA", "NVIDIA", "USA"),
    "애플": ("AAPL", "Apple", "USA"),
    "마이크로소프트": ("MSFT", "Microsoft", "USA"),
    "메타": ("META", "Meta Platforms", "USA"),
    "구글": ("GOOGL", "Alphabet", "USA"),
    "알파벳": ("GOOGL", "Alphabet", "USA"),
    "아마존": ("AMZN", "Amazon", "USA"),
    "테슬라": ("TSLA", "Tesla", "USA"),
    "브로드컴": ("AVGO", "Broadcom", "USA"),
    "팔란티어": ("PLTR", "Palantir", "USA"),
    "넷플릭스": ("NFLX", "Netflix", "USA"),
    "코스트코": ("COST", "Costco", "USA"),
    "비스트라": ("VST", "Vistra", "USA"),
    "암": ("ARM", "Arm Holdings", "USA"),
}

KR_FALLBACK_POOL = [
    ("005930", "삼성전자", "KOSPI"), ("000660", "SK하이닉스", "KOSPI"),
    ("035420", "NAVER", "KOSPI"), ("035720", "카카오", "KOSPI"),
    ("005380", "현대차", "KOSPI"), ("000270", "기아", "KOSPI"),
    ("012450", "한화에어로스페이스", "KOSPI"), ("267260", "HD현대일렉트릭", "KOSPI"),
    ("329180", "HD현대중공업", "KOSPI"), ("009540", "HD한국조선해양", "KOSPI"),
    ("042660", "한화오션", "KOSPI"), ("064350", "현대로템", "KOSPI"),
    ("079550", "LIG넥스원", "KOSPI"), ("207940", "삼성바이오로직스", "KOSPI"),
    ("068270", "셀트리온", "KOSPI"), ("034020", "두산에너빌리티", "KOSPI"),
    ("298040", "효성중공업", "KOSPI"), ("010120", "LS ELECTRIC", "KOSPI"),
    ("042700", "한미반도체", "KOSPI"), ("259960", "크래프톤", "KOSPI"),
    ("005490", "POSCO홀딩스", "KOSPI"), ("373220", "LG에너지솔루션", "KOSPI"),
    ("105560", "KB금융", "KOSPI"), ("055550", "신한지주", "KOSPI"),
    ("086790", "하나금융지주", "KOSPI"), ("010140", "삼성중공업", "KOSPI"),
    ("196170", "알테오젠", "KOSDAQ"), ("247540", "에코프로비엠", "KOSDAQ"),
    ("086520", "에코프로", "KOSDAQ"), ("277810", "레인보우로보틱스", "KOSDAQ"),
    ("141080", "리가켐바이오", "KOSDAQ"), ("000250", "삼천당제약", "KOSDAQ"),
    ("058470", "리노공업", "KOSDAQ"), ("214150", "클래시스", "KOSDAQ"),
    ("214450", "파마리서치", "KOSDAQ"), ("028300", "HLB", "KOSDAQ"),
]

US_AUTO_POOL = [
    ("NVDA", "NVIDIA", "USA"), ("AAPL", "Apple", "USA"), ("MSFT", "Microsoft", "USA"),
    ("AMZN", "Amazon", "USA"), ("META", "Meta Platforms", "USA"), ("GOOGL", "Alphabet", "USA"),
    ("AVGO", "Broadcom", "USA"), ("TSLA", "Tesla", "USA"), ("PLTR", "Palantir", "USA"),
    ("NFLX", "Netflix", "USA"), ("COST", "Costco", "USA"), ("GE", "GE Aerospace", "USA"),
    ("VST", "Vistra", "USA"), ("ARM", "Arm Holdings", "USA"), ("AMD", "AMD", "USA"),
    ("TSM", "TSMC", "USA"), ("LLY", "Eli Lilly", "USA"), ("JPM", "JPMorgan", "USA"),
    ("V", "Visa", "USA"), ("MA", "Mastercard", "USA"), ("UNH", "UnitedHealth", "USA"),
    ("CRWD", "CrowdStrike", "USA"), ("PANW", "Palo Alto", "USA"), ("NOW", "ServiceNow", "USA"),
    ("ANET", "Arista Networks", "USA"), ("APP", "AppLovin", "USA"), ("CEG", "Constellation Energy", "USA"),
    ("AXON", "Axon Enterprise", "USA"), ("SPOT", "Spotify", "USA"), ("UBER", "Uber", "USA"),
    ("MELI", "MercadoLibre", "USA"), ("ISRG", "Intuitive Surgical", "USA"),
    ("GS", "Goldman Sachs", "USA"), ("CAT", "Caterpillar", "USA"), ("ETN", "Eaton", "USA"),
    ("HWM", "Howmet Aerospace", "USA"),
]

ETF_ETN_KEYWORDS = (
    "KODEX", "TIGER", "ACE", "RISE", "SOL", "PLUS", "HANARO", "KOSEF",
    "KIWOOM", "TIMEFOLIO", "WOORI", "KBSTAR", "ARIRANG", "BNK", "1Q",
    "FOCUS", "ETN", "스팩", "SPAC", "리츠", "인프라", "인버스",
    "레버리지", "선물", "채권", "국고채", "머니마켓", "CD금리", "KOFR",
    "액티브", "트레져", "마이다스",
)


def is_clean_kr_stock(code: str, name: str) -> bool:
    """ETF·ETN·스팩·리츠·우선주 제외하고 일반 개별 종목만 통과"""
    if not re.match(r"^\d{6}$", code):
        return False
    upper_name = name.upper()
    for kw in ETF_ETN_KEYWORDS:
        if kw in upper_name:
            return False
    if (not code.endswith("0")) and re.search(r"(\d*우[BC]?|\(전환\))$", name):
        return False
    return True


def _parse_naver_sise_html(html_text: str, market_label: str) -> list:
    """네이버 증권 시세 랭킹 페이지 HTML에서 (code, name, market) 목록 추출"""
    items = []
    seen = set()
    pattern = r'href=["\']/item/main\.(?:naver|nhn)\?code=(\d{6})["\'][^>]*>([^<]+)</a>'
    for code, raw_name in re.findall(pattern, html_text):
        name = html_lib.unescape(raw_name).strip()
        if not name or code in seen:
            continue
        if is_clean_kr_stock(code, name):
            seen.add(code)
            items.append((code, name, market_label))
    return items


@st.cache_data(ttl=1800)
def fetch_kr_auto_universe(mode: str, max_count: int = 40) -> tuple:
    """네이버 증권 랭킹 페이지에서 당일 스캔 대상 종목을 자동 수집"""
    if mode == "신고가+거래상위":
        urls = [
            ("https://finance.naver.com/sise/sise_new_high.naver?sosok=0", "KOSPI"),
            ("https://finance.naver.com/sise/sise_new_high.naver?sosok=1", "KOSDAQ"),
            ("https://finance.naver.com/sise/sise_quant.naver?sosok=0", "KOSPI"),
            ("https://finance.naver.com/sise/sise_quant.naver?sosok=1", "KOSDAQ"),
        ]
        src_label = "네이버 증권 52주 신고가 + 거래 상위 자동 수집"
    elif mode == "시가총액상위":
        urls = [
            ("https://finance.naver.com/sise/sise_market_sum.naver?sosok=0&page=1", "KOSPI"),
            ("https://finance.naver.com/sise/sise_market_sum.naver?sosok=1&page=1", "KOSDAQ"),
        ]
        src_label = "네이버 증권 코스피·코스닥 시가총액 상위 자동 수집"
    else:
        urls = [
            ("https://finance.naver.com/sise/sise_rise.naver?sosok=0", "KOSPI"),
            ("https://finance.naver.com/sise/sise_rise.naver?sosok=1", "KOSDAQ"),
        ]
        src_label = "네이버 증권 코스피·코스닥 당일 강세(상승률 상위) 자동 수집"

    collected = []
    seen_codes = set()
    per_source_cap = max(12, max_count // len(urls) + 6)

    for url, mkt_lbl in urls:
        try:
            resp = requests.get(url, headers=HTTP_HEADERS, timeout=7)
            resp.raise_for_status()
            html_text = resp.content.decode("cp949", errors="ignore")
            parsed = _parse_naver_sise_html(html_text, mkt_lbl)[:per_source_cap]
            for item in parsed:
                if item[0] not in seen_codes:
                    seen_codes.add(item[0])
                    collected.append(item)
        except Exception:
            continue

    if len(collected) < 8:
        return KR_FALLBACK_POOL[:max_count], "내장 국내 대표 주도주 풀 (자동 백업)"

    return collected[:max_count], src_label


def render_section_header(num: int, title: str, subtitle: str = ""):
    sub_html = f'<span class="section-sub">{subtitle}</span>' if subtitle else ""
    st.markdown(
        f"""
        <div class="section-bar">
          <span class="section-num">{num}</span>
          <span class="section-title">{title}</span>
          {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# 1. 한글 종목명 -> 코드 검색
# =========================================================
def _clean_us_code(raw_code: str) -> str:
    code = str(raw_code).strip().upper()
    for suffix in (".OQ", ".UQ", ".O", ".N", ".A", ".K"):
        if code.endswith(suffix):
            return code[: -len(suffix)]
    return code


@st.cache_data(ttl=86400)
def load_krx_master() -> pd.DataFrame:
    try:
        url = "https://kind.krx.co.kr/corpgeneral/corpList.do?method=download&searchType=13"
        resp = requests.get(url, headers=HTTP_HEADERS, timeout=8)
        resp.raise_for_status()
        html_text = resp.content.decode("cp949", errors="ignore")
        tables = pd.read_html(io.StringIO(html_text))
        if not tables:
            return pd.DataFrame()
        df = tables[0]
        if "회사명" in df.columns and "종목코드" in df.columns:
            out = df[["회사명", "종목코드"]].copy()
            out["종목코드"] = out["종목코드"].astype(str).str.zfill(6)
            return out
    except Exception:
        pass
    return pd.DataFrame()


@st.cache_data(ttl=3600)
def search_stock_candidates(query: str, prefer_korean: bool = True) -> list:
    q = str(query).strip()
    if not q:
        return []

    candidates = []
    seen = set()

    def add_item(code: str, name: str, market: str):
        key = (code.upper(), market.upper())
        if key not in seen:
            seen.add(key)
            candidates.append({
                "code": code.upper(),
                "name": name,
                "market": market.upper(),
                "label": f"{name} ({code.upper()} · {market.upper()})",
            })

    m_kr = re.match(r"^(\d{6})(?:\.(KS|KQ))?$", q.upper())
    if m_kr:
        code6 = m_kr.group(1)
        mkt = "KOSDAQ" if m_kr.group(2) == "KQ" else "KOSPI"
        found_name = None
        try:
            r = requests.get(
                "https://ac.stock.naver.com/ac",
                params={"q": code6, "target": "stock"},
                headers=HTTP_HEADERS,
                timeout=4,
            )
            if r.ok:
                for it in r.json().get("items", []):
                    if str(it.get("code", "")).strip() == code6:
                        found_name = it.get("name", code6)
                        mkt = it.get("typeCode", mkt)
                        break
        except Exception:
            pass
        add_item(code6, found_name or code6, mkt)

    q_upper = q.upper()
    for alias, (code, name, mkt) in BUILTIN_ALIASES.items():
        if q_upper == alias.upper() or q_upper in alias.upper() or q_upper in name.upper():
            if prefer_korean and mkt == "USA" and q_upper != alias.upper():
                continue
            add_item(code, name, mkt)

    try:
        r = requests.get(
            "https://ac.stock.naver.com/ac",
            params={"q": q, "target": "stock"},
            headers=HTTP_HEADERS,
            timeout=5,
        )
        if r.ok:
            items = r.json().get("items", [])
            for it in items:
                nation = str(it.get("nationCode", "")).upper()
                raw_code = str(it.get("code", "")).strip()
                name = str(it.get("name", raw_code)).strip()
                type_code = str(it.get("typeCode", "")).upper()

                if nation == "KOR" and re.match(r"^\d{6}$", raw_code):
                    mkt = type_code if type_code in ("KOSPI", "KOSDAQ", "KONEX") else "KOR"
                    add_item(raw_code, name, mkt)
                elif nation == "USA" and raw_code:
                    clean_code = _clean_us_code(raw_code)
                    add_item(clean_code, name, type_code or "USA")
    except Exception:
        pass

    if prefer_korean and len(candidates) == 0:
        krx_df = load_krx_master()
        if not krx_df.empty:
            matched = krx_df[krx_df["회사명"].str.contains(q, case=False, na=False)].head(10)
            for _, row in matched.iterrows():
                add_item(row["종목코드"], row["회사명"], "KRX")

    if re.match(r"^[A-Z]{1,5}(?:-[A-Z])?$", q_upper) and (not prefer_korean or len(candidates) == 0):
        add_item(q_upper, q_upper, "USA")

    if prefer_korean:
        candidates.sort(key=lambda x: (0 if x["market"] in ("KOSPI", "KOSDAQ", "KRX", "KOR") else 1))
    else:
        candidates.sort(key=lambda x: (0 if x["market"] not in ("KOSPI", "KOSDAQ", "KRX", "KOR") else 1))

    return candidates[:15]


# =========================================================
# 2. 실제 주가 데이터 수집 (국내: 네이버 증권 우선 / 미국: yfinance)
# =========================================================
def _add_indicators(df: pd.DataFrame) -> pd.DataFrame:
    df = df[["Open", "High", "Low", "Close", "Volume"]].dropna().copy()
    df = df[~df.index.duplicated(keep="last")].sort_index()
    df["MA20"] = df["Close"].rolling(20).mean()
    df["MA50"] = df["Close"].rolling(50).mean()
    df["MA200"] = df["Close"].rolling(200).mean()
    df["Vol50"] = df["Volume"].rolling(50).mean()
    df["PctChange"] = df["Close"].pct_change()
    df["PrevVol"] = df["Volume"].shift(1)
    df["VolRatio"] = df["Volume"] / df["Vol50"].replace(0, np.nan)
    return df


def _parse_naver_fchart_bytes(content: bytes) -> pd.DataFrame:
    text = content.decode("cp949", errors="ignore")
    matches = re.findall(r'data="(\d{8}\|[^"]+)"', text)
    rows = []
    for data_str in matches:
        parts = data_str.split("|")
        if len(parts) < 6:
            continue
        try:
            dt = pd.to_datetime(parts[0], format="%Y%m%d")
            o, h, l, c, v = float(parts[1]), float(parts[2]), float(parts[3]), float(parts[4]), float(parts[5])
            if c > 0:
                rows.append((dt, o, h, l, c, v))
        except ValueError:
            continue
    if not rows:
        return pd.DataFrame()
    df = pd.DataFrame(rows, columns=["Date", "Open", "High", "Low", "Close", "Volume"]).set_index("Date")
    return _add_indicators(df)


def _fetch_naver_ohlcv(symbol: str, count: int = 300) -> pd.DataFrame:
    url = "https://fchart.stock.naver.com/sise.nhn"
    params = {"symbol": symbol, "timeframe": "day", "count": count, "requestType": 0}
    resp = requests.get(url, params=params, headers=HTTP_HEADERS, timeout=8)
    resp.raise_for_status()
    return _parse_naver_fchart_bytes(resp.content)


def _fetch_yfinance_ohlcv(ticker: str, period: str = "15mo") -> pd.DataFrame:
    df = yf.download(ticker, period=period, interval="1d", progress=False, auto_adjust=False)
    if df is None or df.empty:
        return pd.DataFrame()
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    if df.index.tz is not None:
        df.index = df.index.tz_localize(None)
    return _add_indicators(df)


@st.cache_data(ttl=900)
def get_price_data(symbol: str, market: str = "AUTO") -> tuple:
    sym = str(symbol).strip().upper()

    naver_index_map = {"^KS11": "KOSPI", "KOSPI": "KOSPI", "^KQ11": "KOSDAQ", "KOSDAQ": "KOSDAQ"}
    if sym in naver_index_map:
        naver_sym = naver_index_map[sym]
        try:
            df = _fetch_naver_ohlcv(naver_sym, count=300)
            if len(df) >= 200:
                return df, "네이버 증권"
        except Exception:
            pass
        yf_sym = "^KS11" if naver_sym == "KOSPI" else "^KQ11"
        return _fetch_yfinance_ohlcv(yf_sym, period="15mo"), "Yahoo Finance (백업)"

    m_kr = re.match(r"^(\d{6})(?:\.(KS|KQ))?$", sym)
    if m_kr:
        code6 = m_kr.group(1)
        try:
            df = _fetch_naver_ohlcv(code6, count=300)
            if len(df) >= 60:
                return df, "네이버 증권"
        except Exception:
            pass
        suffixes = [".KQ", ".KS"] if (m_kr.group(2) == "KQ" or market == "KOSDAQ") else [".KS", ".KQ"]
        for sfx in suffixes:
            df = _fetch_yfinance_ohlcv(code6 + sfx, period="15mo")
            if not df.empty:
                return df, "Yahoo Finance (백업)"
        return pd.DataFrame(), "없음"

    return _fetch_yfinance_ohlcv(sym, period="15mo"), "Yahoo Finance"


# =========================================================
# 3. 시장 진단: 건강한 시장 3대 조건 + 대량 매도일(0.2%) + FTD 탐지
# =========================================================
def detect_distribution_days(df: pd.DataFrame, window: int = 25, include_stalling: bool = True):
    recent = df.iloc[-window:].copy()
    cond_drop = (recent["PctChange"] <= -0.002) & (recent["Volume"] > recent["PrevVol"])
    cond_stall = (
        (recent["PctChange"] > -0.002)
        & (recent["PctChange"] < 0.001)
        & (recent["Volume"] > recent["PrevVol"])
    )
    day_range = (recent["High"] - recent["Low"]).replace(0, np.nan)
    close_pos = (recent["Close"] - recent["Low"]) / day_range
    cond_severe = cond_drop & (close_pos <= 0.25)

    records = []
    dist_dates = []
    for dt, row in recent.iterrows():
        vol_chg = ((row["Volume"] / row["PrevVol"]) - 1) * 100 if row["PrevVol"] > 0 else 0.0
        if cond_drop.loc[dt]:
            kind = "🚨 강한 대량매도(저가마감)" if cond_severe.loc[dt] else "🔴 대량매도(-0.2%↓)"
            records.append({
                "날짜": dt.strftime("%Y-%m-%d"),
                "유형": kind,
                "종가": round(float(row["Close"]), 2),
                "등락률(%)": round(float(row["PctChange"] * 100), 2),
                "전일대비 거래량": f"+{vol_chg:.1f}%",
            })
            dist_dates.append(dt)
        elif include_stalling and cond_stall.loc[dt]:
            records.append({
                "날짜": dt.strftime("%Y-%m-%d"),
                "유형": "🟠 정체일(보합·미세상승+거래량↑)",
                "종가": round(float(row["Close"]), 2),
                "등락률(%)": round(float(row["PctChange"] * 100), 2),
                "전일대비 거래량": f"+{vol_chg:.1f}%",
            })
            dist_dates.append(dt)

    drop_cnt = int(cond_drop.sum())
    stall_cnt = int(cond_stall.sum())
    total_cnt = drop_cnt + (stall_cnt if include_stalling else 0)

    return {
        "drop_count": drop_cnt,
        "stall_count": stall_cnt,
        "total_count": total_cnt,
        "records": list(reversed(records)),
        "dates": dist_dates,
    }


def detect_ftd(df: pd.DataFrame, lookback: int = 45):
    sub = df.iloc[-lookback:].copy()
    if len(sub) < 12:
        return {"detected": False, "events": [], "valid_dates": [], "stage": "데이터 부족"}

    lows = sub["Low"].values
    pcts = sub["PctChange"].values
    vols = sub["Volume"].values
    prev_vols = sub["PrevVol"].values
    idx = sub.index

    events = []
    for i in range(5, len(sub) - 3):
        if lows[i] <= np.min(lows[max(0, i - 10): i + 1]):
            day1 = i if pcts[i] > 0 else i + 1
            if day1 >= len(sub):
                continue
            pivot_low = min(lows[i], lows[day1])

            for d in range(day1 + 1, min(day1 + 7, len(sub))):
                if lows[d] < pivot_low:
                    break
                rally_day = (d - day1) + 1
                if 4 <= rally_day <= 7:
                    if pcts[d] >= 0.017 and vols[d] > prev_vols[d]:
                        still_valid = float(sub["Low"].iloc[d:].min()) >= pivot_low
                        vol_chg = ((vols[d] / prev_vols[d]) - 1) * 100 if prev_vols[d] > 0 else 0.0
                        events.append({
                            "dt": idx[d],
                            "FTD 날짜": idx[d].strftime("%Y-%m-%d"),
                            "저점 날짜": idx[i].strftime("%Y-%m-%d"),
                            "반등 일차": f"{rally_day}거래일째",
                            "상승률": f"+{pcts[d] * 100:.2f}%",
                            "거래량 증감": f"+{vol_chg:.1f}%",
                            "유효 상태": "✅ 저점 유지(유효)" if still_valid else "❌ 저점 이탈(무효)",
                            "is_valid": still_valid,
                        })
                        break

    seen = set()
    uniq_events = []
    for e in reversed(events):
        if e["FTD 날짜"] not in seen:
            seen.add(e["FTD 날짜"])
            uniq_events.append(e)

    latest = df.iloc[-1]
    above_50 = bool(latest["Close"] > latest["MA50"]) if not np.isnan(latest["MA50"]) else False
    above_200 = bool(latest["Close"] > latest["MA200"]) if not np.isnan(latest["MA200"]) else False
    valid_events = [e for e in uniq_events if e["is_valid"]]

    if above_50 and above_200:
        stage = "🟢 4단계 정상 추세 (50·200일선 위 — 비중 80–100%)"
    elif valid_events and above_200:
        stage = "🟢 4단계 복귀 (200일선 회복 — 비중 80–100%)"
    elif valid_events and above_50:
        stage = "🟡 3단계 복귀 (50일선 돌파 — 비중 40–50% 확대)"
    elif valid_events:
        stage = "🔵 2단계 FTD 출현 (선도주 1–2개 시험 매수 10–20%)"
    else:
        stage = "⚪ 1단계 / 관망 (유효 FTD 미출현 — 현금 보유 대기)"

    return {
        "detected": len(valid_events) > 0,
        "events": uniq_events,
        "valid_dates": [e["dt"] for e in valid_events],
        "stage": stage,
    }


def analyze_market(index_ticker: str, include_stalling: bool = True):
    df, source_name = get_price_data(index_ticker)
    if len(df) < 205:
        return None

    latest = df.iloc[-1]
    prev_5 = df.iloc[-6]
    prev_10 = df.iloc[-11]

    above_ma50 = bool(latest["Close"] > latest["MA50"])
    slope_ma50 = bool(latest["MA50"] > prev_5["MA50"])
    slope_ma200 = bool(latest["MA200"] > prev_10["MA200"])

    dist_info = detect_distribution_days(df, window=25, include_stalling=include_stalling)
    ftd_info = detect_ftd(df, lookback=45)

    passed = sum([above_ma50, slope_ma50, slope_ma200])
    dist_days = dist_info["total_count"]

    if passed == 3 and dist_days <= 2:
        status, badge_cls = "🟢 건강한 시장 (정상 매수 가능)", "badge-green"
        action = "3대 조건 충족 · 대량 매도일 2회 이하 → 정상 매수 진행"
    elif dist_days >= 6 or passed <= 1:
        status, badge_cls = "🔴 위험 / 휴식 구간 (매수 중단)", "badge-red"
        action = "신규 매수 중단 · 보유 물량 축소 후 FTD 복귀 대기"
    elif dist_days >= 4:
        status, badge_cls = "🟠 경고 (기관 매도 누적)", "badge-orange"
        action = "신규 매수 중단 · 약한 종목 선별 축소 및 현금 확대"
    elif passed == 2 or dist_days == 3:
        status, badge_cls = "🟡 주의 / 신중 접근 (소액)", "badge-yellow"
        action = "신규 매수 자제(소액 대응) · 보유 종목 약화 여부 점검"
    else:
        status, badge_cls = "🟡 보수적 접근 필요", "badge-yellow"
        action = "방향성 확인 전까지 보수적 대응"

    return {
        "df": df,
        "source": source_name,
        "date": df.index[-1].strftime("%Y-%m-%d"),
        "close": float(latest["Close"]),
        "pct_change": float(latest["PctChange"] * 100),
        "ma50": float(latest["MA50"]),
        "ma200": float(latest["MA200"]),
        "above_ma50": above_ma50,
        "slope_ma50": slope_ma50,
        "slope_ma200": slope_ma200,
        "passed_count": passed,
        "dist_info": dist_info,
        "dist_days": dist_days,
        "ftd_info": ftd_info,
        "status": status,
        "badge_cls": badge_cls,
        "action": action,
    }


# =========================================================
# 4. 개별 종목 평가 + 추세 약화 / 천장 신호 자동 점검
# =========================================================
def detect_weakness_and_climax(df: pd.DataFrame):
    weakness = []
    climax = []
    if len(df) < 60:
        return weakness, climax

    latest = df.iloc[-1]
    prev = df.iloc[-2]
    recent_10 = df.iloc[-10:]
    recent_20 = df.iloc[-20:]

    if latest["Close"] < latest["MA20"]:
        weakness.append("① 이평선 지지 약화: 종가가 20일선 아래로 이탈")
    up_vol = recent_10[recent_10["PctChange"] > 0]["Volume"].mean()
    down_vol = recent_10[recent_10["PctChange"] < 0]["Volume"].mean()
    if pd.notna(up_vol) and pd.notna(down_vol) and down_vol > up_vol * 1.15:
        weakness.append("② 거래량 패턴 역전: 최근 10일 하락일 평균 거래량이 상승일보다 높음")
    slope_now = (df["MA20"].iloc[-1] / df["MA20"].iloc[-6] - 1) if df["MA20"].iloc[-6] > 0 else 0
    slope_prev = (df["MA20"].iloc[-6] / df["MA20"].iloc[-11] - 1) if df["MA20"].iloc[-11] > 0 else 0
    if slope_now < slope_prev * 0.5 and slope_now < 0.01:
        weakness.append("③ 상승 기울기 완만화: 단기(20일선) 상승 탄력 뚜렷하게 둔화")
    high_20 = recent_20["High"].max()
    if (high_20 - latest["Close"]) / high_20 >= 0.12:
        weakness.append("④ 조정 깊이 확대: 최근 20일 고점 대비 12% 이상 하락")
    near_high_fails = ((recent_10["High"] >= high_20 * 0.985) & (recent_10["Close"] < high_20 * 0.96)).sum()
    if near_high_fails >= 2:
        weakness.append("⑤ 전고점 돌파 실패: 최근 10일 내 고점 부근에서 2회 이상 밀림")

    day_range = latest["High"] - latest["Low"]
    if day_range > 0:
        close_pos = (latest["Close"] - latest["Low"]) / day_range
        intraday_gain = (latest["High"] / prev["Close"] - 1)
        if intraday_gain >= 0.04 and close_pos <= 0.30 and latest["PctChange"] < 0.01:
            climax.append("① 급등 후 급락 반전: 장중 4%↑ 급등 후 종가 저가권 마감")
    if latest["Volume"] >= df["Volume"].iloc[-60:].max() * 0.95 and abs(latest["PctChange"]) < 0.015:
        climax.append("② 역대급 거래량 + 주가 정체: 60일 최대급 거래량에도 주가 상승 제한")
    if prev["Open"] > df["High"].iloc[-3] * 1.015 and latest["Close"] < df["High"].iloc[-3]:
        climax.append("③ 추세 후반 갭 상승 후 갭 메워짐")
    max_daily_up = df["PctChange"].iloc[-60:].max()
    if latest["PctChange"] >= max_daily_up * 0.98 and latest["PctChange"] >= 0.07:
        climax.append("④ 추세 중 최대 일일 급등(클라이맥스 매수 소진 경계)")
    atr_5 = ((df["High"] - df["Low"]) / df["Close"]).iloc[-5:].mean()
    atr_30 = ((df["High"] - df["Low"]) / df["Close"]).iloc[-35:-5].mean()
    if atr_30 > 0 and atr_5 > atr_30 * 1.6:
        climax.append("⑤ 주가 변동폭 급격히 확대(최근 5일 변동성이 평소 대비 1.6배↑)")
    if prev["PctChange"] >= 0.04 and latest["PctChange"] <= -0.04:
        climax.append("⑥ 큰 양봉(+4%↑) 직후 큰 음봉(-4%↓) 출현")
    if latest["Close"] < latest["MA50"] and latest["VolRatio"] >= 1.2:
        climax.append("⑦ 거래량 동반하며 50일선 이탈(추세 종료 경고)")

    return weakness, climax


def evaluate_stock(code: str, market_df: pd.DataFrame, market: str = "AUTO"):
    df, source_name = get_price_data(code, market=market)
    if len(df) < 65:
        return None

    latest = df.iloc[-1]
    close = float(latest["Close"])
    ma20 = float(latest["MA20"]) if pd.notna(latest["MA20"]) else close
    ma50 = float(latest["MA50"]) if pd.notna(latest["MA50"]) else close
    ma200 = float(latest["MA200"]) if pd.notna(latest["MA200"]) else 0.0
    vol_ratio = float(latest["VolRatio"]) if pd.notna(latest["VolRatio"]) else 0.0

    high_60 = float(df["High"].iloc[-60:].max())
    low_60 = float(df["Low"].iloc[-60:].min())
    drawdown_from_high = (high_60 - close) / high_60 * 100
    max_base_depth = (high_60 - low_60) / high_60 * 100

    low_40 = float(df["Low"].iloc[-45:-5].min()) if len(df) >= 45 else low_60
    surge_8w = (high_60 / low_40 - 1) * 100 if low_40 > 0 else 0.0

    range_prev_20 = (df["High"].iloc[-40:-20].max() - df["Low"].iloc[-40:-20].min()) / df["High"].iloc[-40:-20].max()
    range_recent_20 = (df["High"].iloc[-20:].max() - df["Low"].iloc[-20:].min()) / df["High"].iloc[-20:].max()
    range_recent_5 = (df["High"].iloc[-5:].max() - df["Low"].iloc[-5:].min()) / df["High"].iloc[-5:].max()
    vcp_contracting = bool(range_recent_20 < range_prev_20 and range_recent_5 < 0.08)

    stock_ret_60 = (close / float(df["Close"].iloc[-60]) - 1) * 100
    mkt_ret_60 = (float(market_df["Close"].iloc[-1]) / float(market_df["Close"].iloc[-60]) - 1) * 100
    rs_diff = stock_ret_60 - mkt_ret_60

    vol_dry_up = bool(float(df["Volume"].iloc[-10:].mean() / latest["Vol50"]) < 0.85) if pd.notna(latest["Vol50"]) and latest["Vol50"] > 0 else False

    above_50 = close > ma50
    above_200 = close > ma200 if ma200 > 0 else True
    good_base_depth = 8.0 <= max_base_depth <= 40.0
    near_pivot = drawdown_from_high <= 10.0
    breakout_vol = bool(latest["PctChange"] > 0.015 and vol_ratio >= 1.5)

    if surge_8w >= 90 and drawdown_from_high <= 25:
        pattern_hint = "HTF(하이 타이트 플래그) 후보"
    elif vcp_contracting and near_pivot:
        pattern_hint = "VCP(변동성 수축) 타이트 구간 후보"
    elif good_base_depth and near_pivot and vol_dry_up:
        pattern_hint = "CWH / DB(베이스 완성·거래량 감소) 후보"
    elif above_50 and abs(close / ma50 - 1) <= 0.03:
        pattern_hint = "50일 이동평균선 반등 후보"
    else:
        pattern_hint = "패턴 형성 중 또는 기준 미달 (차트 육안 확인)"

    weakness_signals, climax_signals = detect_weakness_and_climax(df)

    return {
        "df": df,
        "source": source_name,
        "date": df.index[-1].strftime("%Y-%m-%d"),
        "close": close,
        "pct_change": float(latest["PctChange"] * 100),
        "ma20": ma20,
        "ma50": ma50,
        "ma200": ma200,
        "vol_ratio": vol_ratio,
        "high_60": high_60,
        "low_60": low_60,
        "max_base_depth": max_base_depth,
        "drawdown": drawdown_from_high,
        "stock_ret_60": stock_ret_60,
        "rs_diff": rs_diff,
        "vol_dry_up": vol_dry_up,
        "vcp_contracting": vcp_contracting,
        "surge_8w": surge_8w,
        "above_50": above_50,
        "above_200": above_200,
        "good_base_depth": good_base_depth,
        "near_pivot": near_pivot,
        "breakout_vol": breakout_vol,
        "pattern_hint": pattern_hint,
        "weakness_signals": weakness_signals,
        "climax_signals": climax_signals,
    }


# =========================================================
# 5. 글자 겹침 없는 고가시성 Plotly 일봉 차트
# =========================================================
def fmt_price(val: float, currency: str) -> str:
    return f"{val:,.0f}" if currency == "원" else f"{val:,.2f}"


def draw_market_chart(mkt: dict):
    """제목-범례·마커 글자 겹침을 완전히 없앤 전체 너비용 지수 차트"""
    sub_df = mkt["df"].iloc[-120:]
    fig = make_subplots(
        rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.06, row_heights=[0.74, 0.26]
    )

    fig.add_trace(go.Candlestick(
        x=sub_df.index, open=sub_df["Open"], high=sub_df["High"],
        low=sub_df["Low"], close=sub_df["Close"], name="지수 일봉",
        increasing_line_color="#ef4444", decreasing_line_color="#2563eb"
    ), row=1, col=1)
    fig.add_trace(go.Scatter(
        x=sub_df.index, y=sub_df["MA50"],
        line=dict(color="#f59e0b", width=2.0), name="50일선"
    ), row=1, col=1)
    fig.add_trace(go.Scatter(
        x=sub_df.index, y=sub_df["MA200"],
        line=dict(color="#8b5cf6", width=2.0), name="200일선"
    ), row=1, col=1)

    dist_dates = [d for d in mkt["dist_info"]["dates"] if d in sub_df.index]
    if dist_dates:
        y_span = max(1.0, float(sub_df["High"].max() - sub_df["Low"].min()))
        offset = y_span * 0.035
        fig.add_trace(go.Scatter(
            x=dist_dates,
            y=sub_df.loc[dist_dates, "High"] + offset,
            mode="markers",
            marker=dict(symbol="triangle-down", size=11, color="#dc2626", line=dict(width=1, color="#ffffff")),
            name="대량매도일 (▼)",
            hovertemplate="<b>대량매도일</b><br>날짜: %{x|%Y-%m-%d}<br>종가: %{customdata[0]:,.2f} (%{customdata[1]:+.2f}%)<extra></extra>",
            customdata=np.column_stack([sub_df.loc[dist_dates, "Close"], sub_df.loc[dist_dates, "PctChange"] * 100]),
        ), row=1, col=1)

    ftd_dates = sorted([d for d in mkt["ftd_info"]["valid_dates"] if d in sub_df.index])
    if ftd_dates:
        y_span = max(1.0, float(sub_df["High"].max() - sub_df["Low"].min()))
        offset = y_span * 0.045
        texts = [""] * (len(ftd_dates) - 1) + ["FTD"]
        fig.add_trace(go.Scatter(
            x=ftd_dates,
            y=sub_df.loc[ftd_dates, "Low"] - offset,
            mode="markers+text",
            text=texts,
            textposition="bottom center",
            textfont=dict(size=11, color="#047857", family="Malgun Gothic, Noto Sans KR, sans-serif"),
            marker=dict(symbol="triangle-up", size=12, color="#10b981", line=dict(width=1, color="#ffffff")),
            name="유효 FTD (▲)",
            hovertemplate="<b>유효 FTD</b><br>날짜: %{x|%Y-%m-%d}<br>종가: %{customdata[0]:,.2f} (%{customdata[1]:+.2f}%)<extra></extra>",
            customdata=np.column_stack([sub_df.loc[ftd_dates, "Close"], sub_df.loc[ftd_dates, "PctChange"] * 100]),
        ), row=1, col=1)

    colors = ["#ef4444" if c >= o else "#2563eb" for c, o in zip(sub_df["Close"], sub_df["Open"])]
    fig.add_trace(go.Bar(x=sub_df.index, y=sub_df["Volume"], marker_color=colors, name="거래량", opacity=0.8), row=2, col=1)
    fig.add_trace(go.Scatter(
        x=sub_df.index, y=sub_df["Vol50"],
        line=dict(color="#475569", width=1.4, dash="dot"), name="50일 평균거래량"
    ), row=2, col=1)

    fig.update_layout(
        title=None,
        xaxis_rangeslider_visible=False,
        height=490,
        template="plotly_white",
        font=dict(family="Malgun Gothic, Apple SD Gothic Neo, Noto Sans KR, sans-serif", size=12, color="#1E293B"),
        margin=dict(l=14, r=18, t=54, b=36),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.03,
            xanchor="center",
            x=0.5,
            bgcolor="rgba(255,255,255,0.92)",
            font=dict(size=12),
        ),
        hovermode="x unified",
    )
    fig.update_xaxes(
        rangebreaks=[dict(bounds=["sat", "mon"])],
        tickformat="%y.%m.%d",
        nticks=8,
        showgrid=True,
        gridcolor="#F1F5F9",
    )
    fig.update_yaxes(title_text="지수", row=1, col=1, automargin=True, showgrid=True, gridcolor="#F1F5F9")
    fig.update_yaxes(title_text="거래량", row=2, col=1, automargin=True, showgrid=True, gridcolor="#F1F5F9")
    return fig


def draw_stock_chart(df: pd.DataFrame, currency: str = "원", buy_price: float = None, stop_price: float = None, target1_price: float = None):
    sub_df = df.iloc[-120:]
    fig = make_subplots(
        rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.06, row_heights=[0.74, 0.26]
    )
    fig.add_trace(go.Candlestick(
        x=sub_df.index, open=sub_df["Open"], high=sub_df["High"],
        low=sub_df["Low"], close=sub_df["Close"], name="일봉",
        increasing_line_color="#ef4444", decreasing_line_color="#2563eb"
    ), row=1, col=1)

    fig.add_trace(go.Scatter(x=sub_df.index, y=sub_df["MA20"], line=dict(color="#10b981", width=1.4), name="20일선"), row=1, col=1)
    fig.add_trace(go.Scatter(x=sub_df.index, y=sub_df["MA50"], line=dict(color="#f59e0b", width=2.0), name="50일선"), row=1, col=1)
    fig.add_trace(go.Scatter(x=sub_df.index, y=sub_df["MA200"], line=dict(color="#8b5cf6", width=2.0), name="200일선"), row=1, col=1)

    if target1_price and target1_price > 0:
        fig.add_hline(
            y=target1_price, line_dash="dashdot", line_color="#059669", line_width=1.4,
            annotation_text=f" 1차 매도 +20% ({fmt_price(target1_price, currency)}) ",
            annotation_position="top left",
            annotation_bgcolor="rgba(236,253,245,0.92)",
            annotation_font_color="#065F46",
            row=1, col=1,
        )
    if buy_price and buy_price > 0:
        fig.add_hline(
            y=buy_price, line_dash="dash", line_color="#dc2626", line_width=1.5,
            annotation_text=f" 매수 기준가 ({fmt_price(buy_price, currency)}) ",
            annotation_position="top right",
            annotation_bgcolor="rgba(254,242,242,0.92)",
            annotation_font_color="#991B1B",
            row=1, col=1,
        )
    if stop_price and stop_price > 0:
        fig.add_hline(
            y=stop_price, line_dash="dot", line_color="#475569", line_width=1.5,
            annotation_text=f" 손절선 ({fmt_price(stop_price, currency)}) ",
            annotation_position="bottom right",
            annotation_bgcolor="rgba(241,245,249,0.92)",
            annotation_font_color="#334155",
            row=1, col=1,
        )

    colors = ["#ef4444" if c >= o else "#2563eb" for c, o in zip(sub_df["Close"], sub_df["Open"])]
    fig.add_trace(go.Bar(x=sub_df.index, y=sub_df["Volume"], marker_color=colors, name="거래량", opacity=0.8), row=2, col=1)
    fig.add_trace(go.Scatter(x=sub_df.index, y=sub_df["Vol50"], line=dict(color="#334155", width=1.4, dash="dot"), name="50일 평균거래량"), row=2, col=1)

    fig.update_layout(
        title=None,
        xaxis_rangeslider_visible=False,
        height=540,
        template="plotly_white",
        font=dict(family="Malgun Gothic, Apple SD Gothic Neo, Noto Sans KR, sans-serif", size=12, color="#1E293B"),
        margin=dict(l=14, r=18, t=54, b=36),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.03,
            xanchor="center",
            x=0.5,
            bgcolor="rgba(255,255,255,0.92)",
            font=dict(size=12),
        ),
        hovermode="x unified",
    )
    fig.update_xaxes(
        rangebreaks=[dict(bounds=["sat", "mon"])],
        tickformat="%y.%m.%d",
        nticks=8,
        showgrid=True,
        gridcolor="#F1F5F9",
    )
    fig.update_yaxes(title_text=f"주가 ({currency})", row=1, col=1, automargin=True, showgrid=True, gridcolor="#F1F5F9")
    fig.update_yaxes(title_text="거래량", row=2, col=1, automargin=True, showgrid=True, gridcolor="#F1F5F9")
    return fig


# =========================================================
# 6. 종목 분석 보고서 생성 (HTML / Markdown)
# =========================================================
def get_peg_allocation(peg_val: float):
    if peg_val <= 0:
        return 1.0, "미입력 (기본 100% 기준)"
    if peg_val <= 1.0:
        return 1.0, "풀 포지션 (계획 비중의 100%)"
    if peg_val <= 1.5:
        return 0.5, "절반 비중 (계획 비중의 50%)"
    if peg_val <= 2.0:
        return 0.25, "소규모 시험 매수 (계획 비중의 25%)"
    return 0.0, "매수 회피 (PEG 2.0 이상 고평가)"


def build_reports(
    ticker: str, stock_name: str, currency: str, mkt: dict, res: dict,
    checklist_rows: list, sizing: dict, fig: go.Figure, user_memo: str
):
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    passed_cnt = sum(1 for r in checklist_rows if r["통과"])
    all_passed = passed_cnt == len(checklist_rows)
    verdict = (
        "매수 가능 (13개 전 항목 통과 — 예약 주문 설정)"
        if all_passed
        else f"매수 보류 ({passed_cnt}/{len(checklist_rows)} 통과 — 원칙상 1개라도 미충족 시 대기)"
    )

    p_close = fmt_price(res["close"], currency)
    p_ma20 = fmt_price(res["ma20"], currency)
    p_ma50 = fmt_price(res["ma50"], currency)
    p_ma200 = fmt_price(res["ma200"], currency)
    p_buy = fmt_price(sizing["buy_price"], currency)
    p_stop = fmt_price(sizing["stop_price"], currency)
    p_t1_lo = fmt_price(sizing["buy_price"] * 1.20, currency)
    p_t1_hi = fmt_price(sizing["buy_price"] * 1.25, currency)

    md_lines = [
        f"# 추세추종 종목 정밀 분석 보고서 — {stock_name} ({ticker})",
        f"- **생성 일시:** {now_str} | **기준 종가일:** {res['date']} ({res['source']})",
        f"- **최종 판정:** **{verdict}**",
        "",
        "## 1. 시장 환경 진단",
        f"- **시장 상태:** {mkt['status']} ({mkt['action']})",
        f"- **지수 3대 조건:** 50일선 위({'O' if mkt['above_ma50'] else 'X'}) / 50일선 상향({'O' if mkt['slope_ma50'] else 'X'}) / 200일선 상향({'O' if mkt['slope_ma200'] else 'X'})",
        f"- **최근 25일 대량 매도일:** 총 {mkt['dist_days']}회 (기본 -0.2%↓: {mkt['dist_info']['drop_count']}회, 정체일: {mkt['dist_info']['stall_count']}회)",
        f"- **FTD 복귀 단계:** {mkt['ftd_info']['stage']}",
        "",
        "## 2. 종목 핵심 지표 (실제 종가 기준)",
        f"- **당일 종가:** {p_close} {currency} ({res['pct_change']:+.2f}%)",
        f"- **이동평균선:** 20일선 {p_ma20} | 50일선 {p_ma50} | 200일선 {p_ma200}",
        f"- **상대강도(RS, 60일 지수 대비):** {res['rs_diff']:+.1f}%p (종목 60일 수익률 {res['stock_ret_60']:+.1f}%)",
        f"- **거래량 비율 (50일 평균 대비):** {res['vol_ratio']*100:.0f}% (최근 10일 거래량 마름: {'예' if res['vol_dry_up'] else '아니오'})",
        f"- **베이스 상태:** 12주 고점 대비 -{res['drawdown']:.1f}% | 최대 베이스 깊이 {res['max_base_depth']:.1f}%",
        f"- **패턴 보조 판별:** {res['pattern_hint']}",
        "",
        "## 3. 매수 전 13개 필수 체크리스트",
        "| No. | 구분 | 확인 항목 | 판정 | 근거 |",
        "| :---: | :---: | :--- | :---: | :--- |",
    ]
    for r in checklist_rows:
        md_lines.append(f"| {r['no']} | {r['구분']} | {r['항목']} | {'✅ 통과' if r['통과'] else '❌ 미충족'} | {r['근거']} |")

    md_lines += [
        "",
        "## 4. 포지션 사이징 & 3단계 분할 매도 전략",
        f"- **총 운용 자금:** {sizing['total_capital']:,.0f} {currency} (1회 허용 손실 {sizing['risk_pct']}% = {sizing['max_risk_amt']:,.0f} {currency})",
        f"- **기준 매수가:** {p_buy} {currency} | **손절가 (-{sizing['stop_loss_pct']}%):** {p_stop} {currency}",
        f"- **PEG 비중 적용:** PEG {sizing['peg']:.2f} → {sizing['peg_desc']}",
        f"- **최종 권장 매수 수량:** **{sizing['final_shares']:,}주** (투자금 {sizing['final_invest']:,.0f} {currency})",
        f"- **1차 매도 (+20–25%, 물량 1/2):** {p_t1_lo} – {p_t1_hi} {currency} *(체결 후 잔여 손절선 본전 상향)*",
        "- **2차 매도 (물량 1/4):** 추세 약화 신호 2–3개 동시 출현 시",
        f"- **3차 최종 매도 (잔여 전부):** 종가 기준 50일선({p_ma50}) 이탈 또는 천장 신호 출현 시",
        "",
        "## 5. 자동 감지된 경고 신호 및 메모",
        "- **추세 약화 신호:** " + (", ".join(res["weakness_signals"]) if res["weakness_signals"] else "특이 약화 신호 없음"),
        "- **천장 신호:** " + (", ".join(res["climax_signals"]) if res["climax_signals"] else "특이 천장 신호 없음"),
        f"- **투자자 메모:** {user_memo if user_memo.strip() else '(작성된 메모 없음)'}",
    ]
    md_report = "\n".join(md_lines)

    chart_html = fig.to_html(full_html=False, include_plotlyjs="cdn")
    table_rows_html = "".join([
        f"<tr><td style='text-align:center;font-weight:700'>{r['no']}</td>"
        f"<td style='text-align:center;background:#f8fafc;font-weight:600'>{r['구분']}</td>"
        f"<td>{r['항목']}</td>"
        f"<td style='text-align:center;font-weight:700;color:{'#15803d' if r['통과'] else '#dc2626'}'>{'✅ 통과' if r['통과'] else '❌ 미충족'}</td>"
        f"<td>{r['근거']}</td></tr>"
        for r in checklist_rows
    ])
    weakness_html = "".join(f"<li>{w}</li>" for w in res["weakness_signals"]) or "<li>현재 감지된 추세 약화 신호 없음</li>"
    climax_html = "".join(f"<li>{c}</li>" for c in res["climax_signals"]) or "<li>현재 감지된 천장 신호 없음</li>"

    html_report = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<title>추세추종 종목 분석 보고서 - {stock_name} ({ticker})</title>
<style>
  body {{ font-family: 'Malgun Gothic', 'Apple SD Gothic Neo', 'Noto Sans KR', sans-serif; color:#1e293b; max-width:960px; margin:0 auto; padding:24px; line-height:1.65; }}
  .header {{ background:#0f2942; color:#fff; padding:20px 24px; border-radius:10px; margin-bottom:20px; }}
  .header h1 {{ margin:0 0 6px 0; font-size:22px; }}
  .verdict {{ padding:12px 16px; border-radius:8px; font-weight:700; margin-bottom:18px; background:{'#dcfce7' if all_passed else '#fef2f2'}; color:{'#166534' if all_passed else '#991b1b'}; border-left:5px solid {'#16a34a' if all_passed else '#dc2626'}; }}
  .grid {{ display:grid; grid-template-columns:repeat(4, 1fr); gap:10px; margin-bottom:18px; }}
  .card {{ background:#f8fafc; border:1px solid #e2e8f0; border-radius:8px; padding:12px; }}
  .card .lbl {{ font-size:12px; color:#64748b; }}
  .card .val {{ font-size:18px; font-weight:700; color:#0f2942; margin-top:4px; }}
  h2 {{ border-left:4px solid #0d9488; padding-left:10px; color:#0f2942; font-size:17px; margin-top:24px; }}
  table {{ width:100%; border-collapse:collapse; font-size:13px; margin:10px 0 18px 0; }}
  th {{ background:#1e3a5f; color:#fff; padding:8px; border:1px solid #1e3a5f; }}
  td {{ padding:8px; border:1px solid #cbd5e1; }}
  .box {{ background:#f8fafc; border:1px solid #cbd5e1; border-radius:8px; padding:14px 16px; margin-bottom:14px; }}
  .print-btn {{ float:right; background:#0d9488; color:#fff; border:none; padding:8px 14px; border-radius:6px; cursor:pointer; font-weight:700; }}
  @media print {{ .print-btn {{ display:none; }} body {{ padding:0; }} }}
</style>
</head>
<body>
  <div class="header">
    <button class="print-btn" onclick="window.print()">🖨️ PDF로 인쇄 / 저장</button>
    <h1>추세추종 종목 분석 보고서 : {stock_name} ({ticker})</h1>
    <div style="font-size:13px;color:#cbd5e1">생성일시: {now_str} | 종가 기준일: {res['date']} ({res['source']}) | 패턴 보조판별: {res['pattern_hint']}</div>
  </div>
  <div class="verdict">최종 판정 : {verdict}</div>
  <div class="grid">
    <div class="card"><div class="lbl">당일 종가</div><div class="val">{p_close} {currency} ({res['pct_change']:+.2f}%)</div></div>
    <div class="card"><div class="lbl">60일 상대강도 (RS)</div><div class="val">{res['rs_diff']:+.1f}%p</div></div>
    <div class="card"><div class="lbl">거래량 비율 (50일 평균比)</div><div class="val">{res['vol_ratio']*100:.0f}%</div></div>
    <div class="card"><div class="lbl">12주 고점대비 / 베이스깊이</div><div class="val">-{res['drawdown']:.1f}% / {res['max_base_depth']:.1f}%</div></div>
  </div>
  <h2>1. 실제 일봉 · 이동평균선 · 매매 기준선 차트</h2>
  <div>{chart_html}</div>
  <h2>2. 시장 환경 진단 요약</h2>
  <div class="box">
    <b>시장 판정:</b> {mkt['status']} ({mkt['action']})<br>
    <b>최근 25거래일 대량 매도일:</b> 총 {mkt['dist_days']}회 (기본 -0.2%↓: {mkt['dist_info']['drop_count']}회 / 정체일: {mkt['dist_info']['stall_count']}회)<br>
    <b>FTD 바닥 복귀 단계:</b> {mkt['ftd_info']['stage']}
  </div>
  <h2>3. 매수 전 13개 필수 체크리스트 판정표</h2>
  <table>
    <thead><tr><th style="width:6%">No.</th><th style="width:14%">구분</th><th style="width:42%">확인 항목</th><th style="width:12%">판정</th><th style="width:26%">판정 근거</th></tr></thead>
    <tbody>{table_rows_html}</tbody>
  </table>
  <h2>4. 포지션 사이징 &amp; 3단계 분할 매도 계획</h2>
  <div class="box">
    <b>기준 매수가:</b> {p_buy} {currency} &nbsp;|&nbsp;
    <b>기계적 손절가 (-{sizing['stop_loss_pct']}%):</b> <span style="color:#dc2626;font-weight:700">{p_stop} {currency}</span><br>
    <b>허용 손실액 (총자금 {sizing['risk_pct']}%):</b> {sizing['max_risk_amt']:,.0f} {currency} &nbsp;|&nbsp;
    <b>PEG ({sizing['peg']:.2f}):</b> {sizing['peg_desc']}<br>
    <b>최종 권장 매수 수량:</b> <span style="color:#0f2942;font-size:15px;font-weight:700">{sizing['final_shares']:,}주 (투자금 {sizing['final_invest']:,.0f} {currency})</span>
    <hr style="border:none;border-top:1px solid #e2e8f0;margin:10px 0">
    <b>1차 매도 (+20–25%, 물량 1/2):</b> {p_t1_lo} – {p_t1_hi} {currency} (체결 후 손절선 본전 상향)<br>
    <b>2차 매도 (물량 1/4):</b> 추세 약화 신호 2–3개 동시 출현 시<br>
    <b>3차 최종 매도 (잔여 전부):</b> 종가 기준 50일선 ({p_ma50} {currency}) 이탈 또는 천장 신호 출현 시
  </div>
  <h2>5. 자동 감지된 경고 신호 및 투자자 메모</h2>
  <div class="box">
    <b>추세 약화 신호 (5대 기준):</b><ul>{weakness_html}</ul>
    <b>천장 신호 (7대 기준):</b><ul>{climax_html}</ul>
    <b>투자자 메모:</b> {user_memo if user_memo.strip() else '(없음)'}
  </div>
</body>
</html>"""

    return html_report, md_report


# =========================================================
# 7. 사이드바: 계좌 · 시장 · 리스크 설정
# =========================================================
st.sidebar.header("⚙️ 계좌 · 시장 · 기준 설정")
market_choice = st.sidebar.radio(
    "대상 시장 선택",
    ["🇰🇷 국내 주식 (KOSPI/KOSDAQ)", "🇺🇸 미국 주식 (NASDAQ/S&P500)"]
)
is_korean_market = "국내" in market_choice
mkt_key = "kr" if is_korean_market else "us"

if is_korean_market:
    currency = "원"
    default_capital = 50_000_000
    step_capital = 1_000_000
    index_map = {"KOSPI": "KOSPI", "KOSDAQ": "KOSDAQ"}
    default_search = "네이버"
else:
    currency = "$"
    default_capital = 30_000
    step_capital = 1_000
    index_map = {"NASDAQ": "^IXIC", "S&P 500": "^GSPC"}
    default_search = "엔비디아"

total_capital = st.sidebar.number_input(f"총 운용 자금 ({currency})", min_value=0, value=default_capital, step=step_capital)
risk_pct = st.sidebar.slider("1회 매매 최대 손실 허용률 (%)", 0.5, 2.0, 2.0, 0.5)
stop_loss_pct = st.sidebar.slider("기본 손절폭 (%)", 5.0, 10.0, 8.0, 0.5)
include_stalling = st.sidebar.checkbox("대량 매도일에 '정체일(보합·0.1%미만+거래량↑)' 포함", value=True)
if st.sidebar.button("🔄 최신 시세 새로고침", width="stretch"):
    st.cache_data.clear()
    st.rerun()

# =========================================================
# 8. 상단 배너
# =========================================================
st.markdown(
    """
    <div class="hero-banner">
      <h1>📈 추세추종 실전 매매 시스템 Pro</h1>
      <p>네이버 증권 실전 종가 연동 · 대량 매도일(0.2%) &amp; FTD 자동 탐지 · 전 종목 자동 후보 추천 · 종목 분석 보고서</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# =========================================================
# [섹션 1] 오늘의 시장 환경 진단
# =========================================================
render_section_header(1, "오늘의 시장 환경 진단", "실제 종가 · 건강한 시장 3대 조건 · 대량 매도일(0.2%) · FTD 복귀 단계")

market_data_dict = {}
card_cols = st.columns(len(index_map))

for idx, (label, idx_ticker) in enumerate(index_map.items()):
    mkt = analyze_market(idx_ticker, include_stalling=include_stalling)
    market_data_dict[label] = mkt
    with card_cols[idx]:
        if mkt is None:
            st.error(f"{label} 지수 데이터를 불러오지 못했습니다.")
            continue

        pct_color = "#dc2626" if mkt["pct_change"] >= 0 else "#2563eb"
        pos_txt = "50일선 위 ✅" if mkt["above_ma50"] else "50일선 아래 ❌"
        ma50_dir = "상승 ↗" if mkt["slope_ma50"] else "하락 ↘"
        ma200_dir = "상승 ↗" if mkt["slope_ma200"] else "하락 ↘"

        st.markdown(
            f"""
            <div class="mkt-card">
              <div class="mkt-card-top">
                <span class="mkt-name">{label}</span>
                <span class="mkt-badge {mkt['badge_cls']}">{mkt['status']}</span>
              </div>
              <div class="mkt-meta">기준일: <b>{mkt['date']}</b> ({mkt['source']}) &nbsp;|&nbsp; {mkt['action']}</div>
              <div class="mkt-grid">
                <div class="mkt-stat">
                  <div class="mkt-stat-lbl">지수 종가</div>
                  <div class="mkt-stat-val">{mkt['close']:,.2f}</div>
                  <div class="mkt-stat-sub" style="color:{pct_color}">{mkt['pct_change']:+.2f}% · {pos_txt}</div>
                </div>
                <div class="mkt-stat">
                  <div class="mkt-stat-lbl">이평선 기울기</div>
                  <div class="mkt-stat-val">50일선 {ma50_dir}</div>
                  <div class="mkt-stat-sub">200일선 {ma200_dir}</div>
                </div>
                <div class="mkt-stat">
                  <div class="mkt-stat-lbl">최근 25일 대량매도일</div>
                  <div class="mkt-stat-val">{mkt['dist_days']}회</div>
                  <div class="mkt-stat-sub">-0.2%↓ {mkt['dist_info']['drop_count']}회 · 정체 {mkt['dist_info']['stall_count']}회</div>
                </div>
              </div>
              <div class="mkt-ftd">바닥 복귀(FTD) 상태: {mkt['ftd_info']['stage']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

# 지수 차트는 2열에 구겨 넣지 않고 전체 너비 탭으로 선명하게 제공 (글자 겹침 완전 해소)
with st.expander("📊 코스피 / 코스닥 지수 일봉 차트 · 대량매도일 · FTD 상세 내역 펼쳐보기 (전체 너비)", expanded=False):
    chart_tabs = st.tabs([f"📈 {lbl} 일봉 차트 & 상세 내역" for lbl in index_map.keys()])
    for t_obj, (lbl, _) in zip(chart_tabs, index_map.items()):
        mkt = market_data_dict.get(lbl)
        with t_obj:
            if mkt is None:
                st.warning(f"{lbl} 데이터가 없습니다.")
                continue
            st.markdown(f"#### 📈 {lbl} 일봉 차트 (최근 120거래일 · 출처: {mkt['source']})")
            st.plotly_chart(draw_market_chart(mkt), width="stretch")

            d_col, f_col = st.columns(2)
            with d_col:
                st.markdown("**🔴 최근 25거래일 대량 매도일 내역 (-0.2% 기준)**")
                if mkt["dist_info"]["records"]:
                    st.dataframe(pd.DataFrame(mkt["dist_info"]["records"]), width="stretch", hide_index=True)
                else:
                    st.success("최근 25거래일 내 대량 매도일이 없습니다.")
            with f_col:
                st.markdown("**🟢 최근 45거래일 FTD (+1.7%↑ · 거래량↑) 탐지 내역**")
                if mkt["ftd_info"]["events"]:
                    ftd_df = pd.DataFrame(mkt["ftd_info"]["events"]).drop(columns=["dt", "is_valid"])
                    st.dataframe(ftd_df, width="stretch", hide_index=True)
                else:
                    st.info("최근 45거래일 내 FTD 신호가 감지되지 않았습니다.")

st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

# =========================================================
# 9. 메인 기능 3대 목차 네비게이션 (큰 버튼 · 2~4번 목차 통일)
# =========================================================
if "active_section" not in st.session_state:
    st.session_state["active_section"] = 2

nav1, nav2, nav3 = st.columns(3)
with nav1:
    if st.button(
        "2️⃣  당일 종가 추세추종 후보 자동 추천",
        type="primary" if st.session_state["active_section"] == 2 else "secondary",
        width="stretch",
    ):
        st.session_state["active_section"] = 2
        st.rerun()
with nav2:
    if st.button(
        "3️⃣  종목명 검색 · 검증 · 보고서 출력",
        type="primary" if st.session_state["active_section"] == 3 else "secondary",
        width="stretch",
    ):
        st.session_state["active_section"] = 3
        st.rerun()
with nav3:
    if st.button(
        "4️⃣  보유 종목 매도 · 약화 · 천장 점검",
        type="primary" if st.session_state["active_section"] == 4 else "secondary",
        width="stretch",
    ):
        st.session_state["active_section"] = 4
        st.rerun()

valid_markets = [m for m in market_data_dict.values() if m is not None]
base_mkt = valid_markets[0] if valid_markets else None


def stock_search_widget(key_prefix: str, default_query: str):
    q = st.text_input(
        "종목명 또는 코드 검색 (예: 네이버, 삼성전자, 알테오젠, 035420, 엔비디아, NVDA)",
        value=default_query,
        key=f"{key_prefix}_{mkt_key}_query",
    ).strip()
    if not q:
        return None
    candidates = search_stock_candidates(q, prefer_korean=is_korean_market)
    if not candidates:
        st.warning(f"'{q}'에 해당하는 종목을 찾지 못했습니다. 정확한 종목명이나 6자리 코드를 입력해 주세요.")
        return None
    if len(candidates) == 1:
        picked = candidates[0]
        st.caption(f"✅ 선택된 종목: **{picked['label']}**")
        return picked
    labels = [c["label"] for c in candidates]
    sel_label = st.selectbox("검색 결과에서 종목 선택", labels, index=0, key=f"{key_prefix}_{mkt_key}_select")
    return next(c for c in candidates if c["label"] == sel_label)


def run_parallel_scan(stock_items: list, base_mkt_df: pd.DataFrame, currency_str: str):
    """멀티스레드로 수십 개 종목을 빠르게 병렬 스캔"""
    results = []
    progress = st.progress(0, text="실제 종가 데이터 수집 및 추세추종 조건 분석 중...")
    total = len(stock_items)

    def _worker(item):
        code, name, mkt_lbl = item
        r = evaluate_stock(code, base_mkt_df, market=mkt_lbl)
        if not r:
            return None
        if r["above_50"] and r["above_200"] and r["rs_diff"] > 0 and r["breakout_vol"] and r["near_pivot"]:
            signal = "1. 🔥 돌파 매수 검토"
        elif r["above_50"] and r["above_200"] and r["rs_diff"] > 0 and r["good_base_depth"] and r["near_pivot"]:
            signal = "2. 👀 관심 (돌파 임박)"
        elif r["above_50"] and r["rs_diff"] > 0:
            signal = "3. 📈 강세 추세 유지"
        else:
            signal = "4. ⏸️ 조건 미달"

        return {
            "판정": signal,
            "종목명": name,
            "코드": code,
            "시장": mkt_lbl,
            "당일종가": round(r["close"], 0 if currency_str == "원" else 2),
            "등락률(%)": round(r["pct_change"], 2),
            "거래량비율(%)": round(r["vol_ratio"] * 100, 0),
            "상대강도RS(%p)": round(r["rs_diff"], 1),
            "고점대비(%)": round(-r["drawdown"], 1),
            "베이스깊이(%)": round(r["max_base_depth"], 1),
            "거래량마름": "💧" if r["vol_dry_up"] else "-",
            "패턴 힌트": r["pattern_hint"],
        }

    done = 0
    with ThreadPoolExecutor(max_workers=8) as ex:
        futures = {ex.submit(_worker, item): item for item in stock_items}
        for fut in as_completed(futures):
            done += 1
            res_row = fut.result()
            if res_row:
                results.append(res_row)
            progress.progress(done / total, text=f"스캔 진행 중... ({done}/{total}개 완료)")
    progress.empty()
    return results


# =========================================================
# [섹션 2] 당일 종가 추세추종 후보 자동 추천
# =========================================================
if st.session_state["active_section"] == 2:
    render_section_header(2, "당일 종가 추세추종 후보 자동 추천", "종목 입력 불필요 · 네이버 증권 52주 신고가/시총/거래 상위 자동 스캔")

    if base_mkt is None:
        st.error("시장 지수 데이터를 불러올 수 없어 스캔을 실행할 수 없습니다.")
    else:
        opt_c1, opt_c2, opt_c3 = st.columns([2.2, 1.2, 1.2])
        with opt_c1:
            if is_korean_market:
                scan_mode = st.selectbox(
                    "자동 스캔 대상 선택 (종목명 직접 입력 불필요)",
                    [
                        "🔥 52주 신고가 + 거래 상위 주도주 자동 스캔 (추세추종 추천)",
                        "🏢 코스피·코스닥 시가총액 상위 대형주 자동 스캔",
                        "📈 코스피·코스닥 당일 상승률 상위 강세주 자동 스캔",
                        "✏️ 내 관심 종목만 직접 입력해서 스캔",
                    ],
                    key="kr_scan_mode",
                )
            else:
                scan_mode = st.selectbox(
                    "자동 스캔 대상 선택",
                    [
                        "🔥 미국 S&P500·나스닥 대표 주도주 36개 자동 스캔",
                        "✏️ 내 관심 종목만 직접 입력해서 스캔",
                    ],
                    key="us_scan_mode",
                )
        with opt_c2:
            max_scan_n = st.slider("자동 스캔 종목 수", min_value=20, max_value=80, value=40, step=10, disabled=("직접 입력" in scan_mode))
        with opt_c3:
            st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
            run_scan_btn = st.button("🚀 자동 스캔 & 후보 추천 실행", type="primary", width="stretch")

        manual_input_str = ""
        if "직접 입력" in scan_mode:
            manual_input_str = st.text_area(
                "직접 스캔할 종목명 (쉼표로 구분)",
                value="삼성전자, SK하이닉스, 네이버, 한화에어로스페이스, HD현대일렉트릭, 알테오젠" if is_korean_market else "엔비디아, 애플, 팔란티어, 브로드컴, 테슬라",
                height=72,
            )

        if run_scan_btn:
            if "직접 입력" in scan_mode:
                raw_items = [t.strip() for t in manual_input_str.split(",") if t.strip()]
                target_items = []
                for q in raw_items:
                    cands = search_stock_candidates(q, prefer_korean=is_korean_market)
                    if cands:
                        c0 = cands[0]
                        target_items.append((c0["code"], c0["name"], c0["market"]))
                src_desc = f"직접 입력한 {len(target_items)}개 종목"
            elif is_korean_market:
                mode_key = "신고가+거래상위" if "신고가" in scan_mode else ("시가총액상위" if "시가총액" in scan_mode else "상승률상위")
                with st.spinner("네이버 증권에서 당일 스캔 대상 종목 목록을 자동으로 가져오는 중..."):
                    target_items, src_desc = fetch_kr_auto_universe(mode_key, max_count=max_scan_n)
            else:
                target_items = US_AUTO_POOL[:max_scan_n]
                src_desc = f"미국 대표 주도주 {len(target_items)}개 자동 수집"

            if not target_items:
                st.warning("스캔할 종목을 찾지 못했습니다.")
            else:
                rows = run_parallel_scan(target_items, base_mkt["df"], currency)
                if rows:
                    res_df = pd.DataFrame(rows).sort_values(
                        by=["판정", "상대강도RS(%p)", "거래량비율(%)"],
                        ascending=[True, False, False],
                    ).reset_index(drop=True)
                    st.session_state[f"scan_results_{mkt_key}"] = res_df
                    st.session_state[f"scan_source_{mkt_key}"] = src_desc
                else:
                    st.error("종목 시세를 불러오지 못했습니다. 잠시 후 다시 시도해 주세요.")

        if f"scan_results_{mkt_key}" in st.session_state:
            scan_df = st.session_state[f"scan_results_{mkt_key}"]
            src_desc = st.session_state.get(f"scan_source_{mkt_key}", "")

            c_brk = int((scan_df["판정"] == "1. 🔥 돌파 매수 검토").sum())
            c_watch = int((scan_df["판정"] == "2. 👀 관심 (돌파 임박)").sum())
            c_strong = int((scan_df["판정"] == "3. 📈 강세 추세 유지").sum())

            st.caption(f"📌 스캔 출처: **{src_desc}** (총 {len(scan_df)}개 분석 완료)")
            s1, s2, s3, s4 = st.columns(4)
            s1.metric("🔥 돌파 매수 검토", f"{c_brk}개", "거래량 150%↑ · 고점 인접")
            s2.metric("👀 돌파 임박 관심주", f"{c_watch}개", "50·200일선 위 · 좋은 베이스")
            s3.metric("📈 강세 추세 유지", f"{c_strong}개", "50일선 위 · RS 플러스")
            s4.metric("전체 스캔 종목", f"{len(scan_df)}개", f"기준일 {base_mkt['date']}")

            only_top = st.checkbox("추천 후보(🔥 돌파 · 👀 돌파 임박 · 📈 강세)만 추려서 보기", value=True)
            view_df = scan_df[scan_df["판정"] != "4. ⏸️ 조건 미달"] if only_top else scan_df
            if view_df.empty:
                st.info("현재 선택한 필터에 해당하는 후보가 없어 전체 결과를 표시합니다.")
                view_df = scan_df

            st.dataframe(view_df, width="stretch", hide_index=True, height=430)

            st.markdown("#### 🔍 추천 종목 바로 정밀 검증 · 보고서 생성하기")
            go_c1, go_c2 = st.columns([2.5, 1.5])
            with go_c1:
                pick_name = st.selectbox(
                    "아래 목록에서 종목을 고르면 [3️⃣ 종목명 검색 · 검증 · 보고서] 화면으로 즉시 이동합니다",
                    view_df["종목명"].tolist(),
                    key=f"pick_{mkt_key}",
                )
            with go_c2:
                st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
                if st.button("➡️ 선택한 종목 상세 차트 · 보고서 보기", type="primary", width="stretch"):
                    st.session_state[f"selected_stock_{mkt_key}"] = pick_name
                    st.session_state[f"tab1_{mkt_key}_query"] = pick_name
                    st.session_state["active_section"] = 3
                    st.rerun()
        else:
            st.info("👆 위 **[🚀 자동 스캔 & 후보 추천 실행]** 버튼을 누르시면 종목명을 입력하지 않아도 네이버 증권에서 오늘의 52주 신고가·주도주 목록을 자동으로 수집해 추세추종 후보를 뽑아드립니다.")


# =========================================================
# [섹션 3] 종목명 검색 · 13개 조건 검증 · 보고서 출력
# =========================================================
elif st.session_state["active_section"] == 3:
    render_section_header(3, "종목명 검색 · 13개 조건 검증 · 보고서 출력", "실제 일봉 차트 · 포지션 사이징(PEG 연동) · PDF 인쇄용 보고서")

    if base_mkt is None:
        st.error("시장 지수 데이터를 불러올 수 없어 종목 분석을 진행할 수 없습니다.")
    else:
        default_q = st.session_state.get(f"selected_stock_{mkt_key}", default_search)
        c1, c2, c3 = st.columns([2.2, 1, 1])
        with c1:
            picked_stock = stock_search_widget("tab1", default_q)
        with c2:
            pivot_price = st.number_input(f"돌파 매수 기준가 (0=당일종가, {currency})", min_value=0.0, value=0.0)
        with c3:
            peg_val = st.number_input("PEG 수치 (Npay 증권 확인, 0=미입력)", min_value=0.0, max_value=10.0, value=0.0, step=0.1)

        if picked_stock:
            target_code = picked_stock["code"]
            stock_name = picked_stock["name"]
            stock_mkt = picked_stock["market"]
            res = evaluate_stock(target_code, base_mkt["df"], market=stock_mkt)

            if res is None:
                st.error(f"{stock_name} ({target_code})의 일봉 데이터를 불러오지 못했습니다.")
            else:
                buy_price = pivot_price if pivot_price > 0 else res["close"]
                stop_price = buy_price * (1 - stop_loss_pct / 100)
                target1_price = buy_price * 1.20

                max_risk_amt = total_capital * (risk_pct / 100)
                loss_per_share = buy_price - stop_price
                base_shares = int(max_risk_amt // loss_per_share) if loss_per_share > 0 else 0
                peg_mult, peg_desc = get_peg_allocation(peg_val)
                final_shares = int(base_shares * peg_mult)
                final_invest = final_shares * buy_price

                k1, k2, k3, k4 = st.columns(4)
                k1.metric("당일 종가", f"{fmt_price(res['close'], currency)} {currency}", f"{res['pct_change']:+.2f}% ({res['date']})")
                k2.metric("상대강도 RS (60일)", f"{res['rs_diff']:+.1f}%p", "강세 주도주 ✅" if res["rs_diff"] > 0 else "시장 대비 약세 ❌")
                k3.metric(
                    "거래량 비율 (50일 평균比)",
                    f"{res['vol_ratio']*100:.0f}%",
                    "돌파 거래량 150%↑ 🔥" if res["breakout_vol"] else ("거래량 마름 💧" if res["vol_dry_up"] else "보통")
                )
                k4.metric("12주 고점 대비", f"-{res['drawdown']:.1f}%", f"최대 베이스 깊이 {res['max_base_depth']:.1f}%")

                st.markdown(f"#### 📊 {stock_name} ({target_code}) 실제 일봉 및 매매 기준선 차트")
                st.caption(f"🔎 **자동 패턴 보조 힌트:** {res['pattern_hint']} &nbsp;|&nbsp; **데이터 출처:** {res['source']} ({res['date']})")

                stock_fig = draw_stock_chart(
                    res["df"], currency=currency,
                    buy_price=buy_price, stop_price=stop_price, target1_price=target1_price
                )
                st.plotly_chart(stock_fig, width="stretch")

                left_col, right_col = st.columns([1.25, 1])
                with left_col:
                    st.subheader("✅ 매수 전 13개 필수 체크리스트")
                    m_sector = st.checkbox("4. [수동] 현재 돈이 몰리는 강세 업종(1–3개월 상위 / 52주 신고가 3개↑)인가?", value=True)
                    m_watch = st.checkbox("6. [수동] 관심 종목 리스트에 미리 등록했고 등록 이유가 유효한가?", value=True)
                    m_pattern = st.checkbox("9. [수동] 위 실제 차트에서 매수 패턴(CWH·VCP·DB·HTF·50일선 반등)이 완성됐는가?", value=False)
                    m_reserve = st.checkbox("13. [수동] 증권 앱에 손절 예약 주문을 설정했는가(또는 설정할 예정인가)?", value=False)

                    peg_ok = (peg_val == 0.0) or (peg_val < 2.0)
                    checklist_rows = [
                        {"no": 1, "구분": "시장 환경", "항목": "지수가 50일선 위에 있는가?", "통과": base_mkt["above_ma50"], "근거": f"지수 {base_mkt['close']:,.1f} vs 50일선 {base_mkt['ma50']:,.1f}"},
                        {"no": 2, "구분": "시장 환경", "항목": "지수 50·200일선 기울기가 상향인가?", "통과": base_mkt["slope_ma50"] and base_mkt["slope_ma200"], "근거": f"50일({'↗' if base_mkt['slope_ma50'] else '↘'}) / 200일({'↗' if base_mkt['slope_ma200'] else '↘'})"},
                        {"no": 3, "구분": "시장 환경", "항목": "최근 25거래일 대량매도일 2회 이하인가?", "통과": base_mkt["dist_days"] <= 2, "근거": f"누적 {base_mkt['dist_days']}회"},
                        {"no": 4, "구분": "종목 선택", "항목": "돈이 몰리는 강세 업종에 속하는가?", "통과": m_sector, "근거": "사용자 확인"},
                        {"no": 5, "구분": "종목 선택", "항목": "지수 대비 상대강도(RS)가 강한가?", "통과": res["rs_diff"] > 0, "근거": f"60일 초과수익 {res['rs_diff']:+.1f}%p"},
                        {"no": 6, "구분": "종목 선택", "항목": "관심 종목 리스트 등록 및 이유 유효한가?", "통과": m_watch, "근거": "사용자 확인"},
                        {"no": 7, "구분": "종목 선택", "항목": "PEG 확인 및 적정 비중을 결정했는가?", "통과": peg_ok, "근거": f"PEG {peg_val:.2f} ({peg_desc})"},
                        {"no": 8, "구분": "패턴·타이밍", "항목": "좋은 베이스(깊이 8–40%, 50·200일선 위)인가?", "통과": res["above_50"] and res["above_200"] and res["good_base_depth"], "근거": f"깊이 {res['max_base_depth']:.1f}% / 50일선 {'위' if res['above_50'] else '아래'}"},
                        {"no": 9, "구분": "패턴·타이밍", "항목": "매수 패턴(CWH·VCP·DB·HTF)이 완성됐는가?", "통과": m_pattern, "근거": res["pattern_hint"]},
                        {"no": 10, "구분": "패턴·타이밍", "항목": "돌파 시 거래량 평소 150% 이상 동반됐는가?", "통과": res["breakout_vol"], "근거": f"50일 평균 대비 {res['vol_ratio']*100:.0f}%"},
                        {"no": 11, "구분": "리스크 관리", "항목": "손절가(-7–10% 이내)를 미리 정했는가?", "통과": 5.0 <= stop_loss_pct <= 10.0, "근거": f"-{stop_loss_pct}% ({fmt_price(stop_price, currency)} {currency})"},
                        {"no": 12, "구분": "리스크 관리", "항목": "최대 손실액이 총자금의 2% 이내인가?", "통과": risk_pct <= 2.0, "근거": f"{risk_pct}% ({max_risk_amt:,.0f} {currency})"},
                        {"no": 13, "구분": "리스크 관리", "항목": "손절 예약 주문을 설정했는가?", "통과": m_reserve, "근거": "사용자 확인"},
                    ]

                    chk_df = pd.DataFrame([
                        {"No": r["no"], "구분": r["구분"], "확인 항목": r["항목"], "판정": "✅" if r["통과"] else "❌", "근거": r["근거"]}
                        for r in checklist_rows
                    ])
                    st.dataframe(chk_df, width="stretch", hide_index=True, height=495)

                with right_col:
                    st.subheader("🛡️ 포지션 사이징 & 분할 매도")
                    st.info(f"""
                    * **기준 매수가:** {fmt_price(buy_price, currency)} {currency}
                    * **기계적 손절가 (-{stop_loss_pct}%):** **{fmt_price(stop_price, currency)} {currency}**
                    * **허용 손실액 ({risk_pct}%):** {max_risk_amt:,.0f} {currency}
                    * **PEG 비중 ({peg_val:.2f}):** {peg_desc}
                    * **최종 매수 수량:** **{final_shares:,}주** (투자금 {final_invest:,.0f} {currency})
                    ---
                    * **1차 매도 (+20–25%, 1/2):** **{fmt_price(buy_price*1.20, currency)} – {fmt_price(buy_price*1.25, currency)} {currency}** *(손절선 본전 상향)*
                    * **2차 매도 (1/4):** 추세 약화 신호 2–3개 출현 시
                    * **3차 매도 (잔여 전부):** 종가 **50일선({fmt_price(res['ma50'], currency)})** 이탈 시
                    """)

                    user_memo = st.text_area("📝 분석 보고서에 넣을 메모 (선택)", placeholder="예: 업종 1등주, 50일선 지지 후 VCP 타이트 구간 형성 중", height=85)

                    sizing_dict = {
                        "total_capital": total_capital,
                        "risk_pct": risk_pct,
                        "max_risk_amt": max_risk_amt,
                        "buy_price": buy_price,
                        "stop_loss_pct": stop_loss_pct,
                        "stop_price": stop_price,
                        "peg": peg_val,
                        "peg_desc": peg_desc,
                        "final_shares": final_shares,
                        "final_invest": final_invest,
                    }

                    html_rep, md_rep = build_reports(
                        target_code, stock_name, currency, base_mkt, res,
                        checklist_rows, sizing_dict, stock_fig, user_memo
                    )

                    st.subheader("📄 종목 분석 보고서 출력")
                    st.caption("HTML 보고서를 내려받아 브라우저에서 연 뒤 우측 상단 'PDF로 인쇄/저장'을 누르면 실제 차트 포함 PDF가 저장됩니다.")
                    b1, b2 = st.columns(2)
                    with b1:
                        st.download_button(
                            label="📥 차트 포함 보고서 (.html / PDF)",
                            data=html_rep.encode("utf-8"),
                            file_name=f"report_{stock_name}_{res['date']}.html",
                            mime="text/html",
                            type="primary",
                            width="stretch",
                        )
                    with b2:
                        st.download_button(
                            label="📝 텍스트 보고서 (.md)",
                            data=md_rep.encode("utf-8"),
                            file_name=f"report_{stock_name}_{res['date']}.md",
                            mime="text/markdown",
                            width="stretch",
                        )


# =========================================================
# [섹션 4] 보유 종목 매도 · 추세 약화 · 천장 신호 점검
# =========================================================
elif st.session_state["active_section"] == 4:
    render_section_header(4, "보유 종목 매도 · 추세 약화 · 천장 신호 점검", "손절선(-7–10%) · 20/50일선 · 5대 약화 신호 · 7대 천장 신호")

    hc1, hc2, hc3 = st.columns([2, 1, 1])
    with hc1:
        hold_picked = stock_search_widget("tab3", default_search)
    with hc2:
        entry_price = st.number_input(f"내 평균 매수가 ({currency})", min_value=0.0, value=0.0, key=f"hold_entry_{mkt_key}")
    with hc3:
        hold_weeks = st.number_input("보유 기간 (주)", min_value=0, value=2, key=f"hold_weeks_{mkt_key}")

    if hold_picked and base_mkt is not None:
        h_res = evaluate_stock(hold_picked["code"], base_mkt["df"], market=hold_picked["market"])
        if h_res:
            ref_entry = entry_price if entry_price > 0 else h_res["close"]
            profit_pct = (h_res["close"] - ref_entry) / ref_entry * 100

            m1, m2, m3 = st.columns(3)
            m1.metric("현재 종가 / 수익률", f"{fmt_price(h_res['close'], currency)} {currency}", f"{profit_pct:+.2f}%" if entry_price > 0 else "평균 매수가 입력 시 계산")
            m2.metric("20일선 / 50일선", fmt_price(h_res["ma20"], currency), f"50일선 {fmt_price(h_res['ma50'], currency)}")
            m3.metric("감지된 경고 신호", f"약화 {len(h_res['weakness_signals'])}개", f"천장 {len(h_res['climax_signals'])}개")

            if entry_price > 0 and profit_pct <= -7.0:
                st.error("🚨 [즉시 손절] 손절선(-7–-10%)에 도달했습니다. 감정 배제 후 기계적으로 매도하세요.")
            elif len(h_res["climax_signals"]) >= 2:
                st.error("🚨 [천장 신호 2개 이상] 단계 무시, 보유 물량 즉시 정리 또는 전량 매도를 검토하세요.")
            elif h_res["close"] < h_res["ma50"]:
                st.error("🚨 [최종 매도] 종가가 50일선 아래로 이탈했습니다.")
            elif len(h_res["weakness_signals"]) >= 4:
                st.error("🚨 [추세 종료 임박] 추세 약화 신호가 4개 이상 동시 출현했습니다. 전량 정리를 검토하세요.")
            elif len(h_res["weakness_signals"]) >= 2:
                st.warning("⚠️ [2차 매도 검토] 추세 약화 신호가 2–3개 동시 출현했습니다. 잔여 물량 1/2(초기 1/4) 매도를 실행하세요.")
            elif entry_price > 0 and profit_pct >= 20.0:
                st.success("💰 [1차 수익 확정] +20–25% 구간 도달! 보유 물량의 1/2을 매도하고 나머지 손절선을 본전 이상으로 올리세요.")
            elif hold_weeks <= 3 and profit_pct < 20.0 and h_res["close"] < h_res["ma20"]:
                st.warning("⚠️ [초반 보유 기준선 이탈] 보유 1–3주·수익 20% 미만 상태에서 종가가 20일선을 이탈했습니다.")
            else:
                st.info("✅ 추세 유지 중입니다. '불안해서' 또는 '충분히 벌었으니까'라는 감정으로 미리 팔지 마세요.")

            w_col, c_col = st.columns(2)
            with w_col:
                st.markdown("**📉 자동 점검: 추세 약화 신호 (5대 기준)**")
                if h_res["weakness_signals"]:
                    for sig in h_res["weakness_signals"]:
                        st.write(f"- {sig}")
                else:
                    st.write("- 감지된 약화 신호 없음")
            with c_col:
                st.markdown("**🏔️ 자동 점검: 천장 신호 (7대 기준)**")
                if h_res["climax_signals"]:
                    for sig in h_res["climax_signals"]:
                        st.write(f"- {sig}")
                else:
                    st.write("- 감지된 천장 신호 없음")

            st.markdown(f"#### 📊 {hold_picked['name']} ({hold_picked['code']}) 보유 종목 추세 점검 차트")
            st.plotly_chart(
                draw_stock_chart(h_res["df"], currency=currency, buy_price=entry_price if entry_price > 0 else None),
                width="stretch"
            )
