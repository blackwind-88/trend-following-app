import html as html_lib
import io
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta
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
    initial_sidebar_state="auto",
)

# =========================================================
# 0. 네이버 증권 스타일 + 모바일/좁은 화면 반응형 CSS
# =========================================================
st.markdown("""
<style>
  .block-container {
    padding-top: 1.2rem !important;
    padding-bottom: 3rem !important;
    max-width: 1460px;
  }
  .inline-verify-banner {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 10px;
    background: linear-gradient(90deg, #0F2942 0%, #1D4E7A 100%);
    color: #FFFFFF;
    padding: 12px 18px;
    border-radius: 10px;
    margin: 14px 0 12px 0;
  }
  .inline-verify-banner .iv-title {
    font-size: 1.12rem;
    font-weight: 800;
    color: #FFFFFF;
  }
  .inline-verify-banner .iv-sub {
    font-size: 0.86rem;
    color: #CBD5E1;
  }

  /* 상단 메인 배너 */
  .hero-banner {
    background: linear-gradient(135deg, #0F2942 0%, #1B3B5F 100%);
    color: #FFFFFF;
    padding: 18px 24px;
    border-radius: 14px;
    margin-bottom: 16px;
    box-shadow: 0 4px 14px rgba(15, 41, 66, 0.14);
  }
  .hero-banner h1 {
    margin: 0 0 6px 0;
    font-size: 1.65rem !important;
    font-weight: 800 !important;
    color: #FFFFFF !important;
    letter-spacing: -0.4px;
  }
  .hero-banner p {
    margin: 0;
    font-size: 0.94rem;
    color: #CBD5E1;
  }

  /* 통일된 번호 목차 헤더 (1 ~ 5) */
  .section-bar {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
    background: #F1F5F9;
    border-left: 6px solid #0F2942;
    padding: 11px 16px;
    border-radius: 0 10px 10px 0;
    margin: 16px 0 12px 0;
  }
  .section-num {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 32px;
    height: 32px;
    border-radius: 9px;
    background: #0F2942;
    color: #FFFFFF;
    font-size: 1.1rem;
    font-weight: 800;
    flex-shrink: 0;
  }
  .section-title {
    font-size: 1.26rem;
    font-weight: 800;
    color: #0F2942;
    margin: 0;
    line-height: 1.3;
  }
  .section-sub {
    font-size: 0.88rem;
    color: #475569;
    margin-left: auto;
  }

  /* 지수 진단 카드 */
  .mkt-card {
    background: #FFFFFF;
    border: 1.5px solid #CBD5E1;
    border-radius: 12px;
    padding: 15px 18px;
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
    font-size: 1.3rem;
    font-weight: 800;
    color: #0F2942;
  }
  .mkt-badge {
    padding: 5px 11px;
    border-radius: 999px;
    font-size: 0.88rem;
    font-weight: 700;
  }
  .badge-green  { background: #DCFCE7; color: #166534; }
  .badge-yellow { background: #FEF9C3; color: #854D0E; }
  .badge-orange { background: #FFEDD5; color: #9A3412; }
  .badge-red    { background: #FEE2E2; color: #991B1B; }

  .mkt-meta {
    font-size: 0.86rem;
    color: #475569;
    margin-bottom: 11px;
  }
  .mkt-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 9px;
    margin-bottom: 11px;
  }
  .mkt-stat {
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: 9px 11px;
  }
  .mkt-stat-lbl {
    font-size: 0.8rem;
    color: #64748B;
    font-weight: 600;
    margin-bottom: 3px;
  }
  .mkt-stat-val {
    font-size: 1.2rem;
    font-weight: 800;
    color: #0F172A;
    line-height: 1.25;
  }
  .mkt-stat-sub {
    font-size: 0.8rem;
    color: #334155;
    margin-top: 3px;
    font-weight: 600;
  }
  .mkt-ftd {
    background: #EFF6FF;
    border: 1px solid #BFDBFE;
    color: #1E3A8A;
    padding: 9px 12px;
    border-radius: 8px;
    font-size: 0.88rem;
    font-weight: 600;
  }
  .mkt-ftd-warn {
    background: #FEF2F2;
    border: 1px solid #FECACA;
    color: #991B1B;
    padding: 9px 12px;
    border-radius: 8px;
    font-size: 0.88rem;
    font-weight: 600;
  }

  /* 네이버 증권 스타일 차트 상단 요약 바 */
  .naver-chart-bar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 10px;
    background: #FFFFFF;
    border: 1px solid #DCE3EC;
    border-radius: 10px;
    padding: 10px 14px;
    margin: 6px 0 10px 0;
    font-size: 0.9rem;
    color: #1E293B;
  }
  .naver-price-big {
    font-size: 1.22rem;
    font-weight: 800;
    color: #0F172A;
  }
  .naver-up { color: #E12343; font-weight: 700; }
  .naver-dn { color: #1763B6; font-weight: 700; }
  .ma-pill {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    padding: 3px 8px;
    border-radius: 6px;
    font-size: 0.84rem;
    font-weight: 600;
  }
  .dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    display: inline-block;
  }

  /* 메인 메뉴 네비게이션 버튼 */
  div[data-testid="stHorizontalBlock"] button[kind="primary"] {
    background-color: #0F2942 !important;
    border: 2px solid #0F2942 !important;
    color: #FFFFFF !important;
    font-size: 0.98rem !important;
    font-weight: 800 !important;
    min-height: 52px !important;
    border-radius: 10px !important;
  }
  div[data-testid="stHorizontalBlock"] button[kind="secondary"] {
    background-color: #FFFFFF !important;
    border: 2px solid #CBD5E1 !important;
    color: #1E293B !important;
    font-size: 0.96rem !important;
    font-weight: 700 !important;
    min-height: 52px !important;
    border-radius: 10px !important;
  }
  div[data-testid="stHorizontalBlock"] button[kind="secondary"]:hover {
    border-color: #03C75A !important;
    color: #039B46 !important;
    background-color: #F0FDF4 !important;
  }

  button[data-baseweb="tab"] p {
    font-size: 1.02rem !important;
    font-weight: 700 !important;
  }

  div[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #DCE3EC;
    border-radius: 10px;
    padding: 11px 13px;
  }
  div[data-testid="stMetricLabel"] p {
    font-size: 0.86rem !important;
    font-weight: 700 !important;
    color: #475569 !important;
  }
  div[data-testid="stMetricValue"] {
    font-size: 1.38rem !important;
    font-weight: 800 !important;
    color: #0F2942 !important;
  }

  /* 좁은 화면(태블릿·모바일) 반응형 레이아웃 보정 */

  /* 실시간 시세 & 밸류에이션(PER·시가배당률) 패널 */
  .rt-panel {
    background: #FFFFFF;
    border: 1.5px solid #CBD5E1;
    border-radius: 12px;
    padding: 15px 18px;
    margin: 8px 0 14px 0;
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
  }
  .rt-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
    border-bottom: 1px solid #E2E8F0;
    padding-bottom: 10px;
    margin-bottom: 12px;
  }
  .rt-title-wrap {
    display: flex;
    align-items: baseline;
    flex-wrap: wrap;
    gap: 10px;
  }
  .rt-price {
    font-size: 1.72rem;
    font-weight: 800;
    color: #0F172A;
    letter-spacing: -0.5px;
  }
  .rt-chg-up { font-size: 1.05rem; font-weight: 800; color: #E12343; }
  .rt-chg-dn { font-size: 1.05rem; font-weight: 800; color: #1763B6; }
  .rt-chg-flat { font-size: 1.05rem; font-weight: 700; color: #475569; }
  .rt-badge-live {
    display: inline-block;
    background: #DCFCE7;
    color: #166534;
    font-size: 0.78rem;
    font-weight: 800;
    padding: 3px 9px;
    border-radius: 999px;
  }
  .rt-badge-close {
    display: inline-block;
    background: #F1F5F9;
    color: #475569;
    font-size: 0.78rem;
    font-weight: 700;
    padding: 3px 9px;
    border-radius: 999px;
  }
  .rt-badge-over {
    display: inline-block;
    background: #FEF3C7;
    color: #92400E;
    font-size: 0.8rem;
    font-weight: 700;
    padding: 3px 9px;
    border-radius: 6px;
  }
  .rt-time {
    font-size: 0.82rem;
    color: #64748B;
    font-weight: 600;
  }
  .val-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
    margin-bottom: 11px;
  }
  .val-card {
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 9px;
    padding: 10px 13px;
  }
  .val-card.highlight-per {
    background: #EFF6FF;
    border-color: #BFDBFE;
  }
  .val-card.highlight-div {
    background: #F0FDF4;
    border-color: #BBF7D0;
  }
  .val-lbl {
    font-size: 0.8rem;
    color: #475569;
    font-weight: 700;
    margin-bottom: 3px;
  }
  .val-num {
    font-size: 1.32rem;
    font-weight: 800;
    color: #0F2942;
    line-height: 1.25;
  }
  .val-sub {
    font-size: 0.8rem;
    color: #475569;
    margin-top: 3px;
    font-weight: 600;
  }
  .rt-strip {
    display: flex;
    flex-wrap: wrap;
    gap: 8px 18px;
    background: #F8FAFC;
    border-top: 1px dashed #CBD5E1;
    padding: 9px 12px;
    border-radius: 7px;
    font-size: 0.84rem;
    color: #334155;
  }
  .rt-strip b { color: #0F172A; }

  /* 구 네이버금융 스타일 기업실적분석 표 (모바일 스크롤 겹침 완전 차단) */
  .naver-fin-wrap {
    background: #FFFFFF;
    border: 1px solid #D5DCE4;
    border-radius: 10px;
    padding: 12px 14px;
    margin: 10px 0 18px 0;
  }
  .naver-fin-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
    flex-wrap: wrap;
    gap: 6px;
  }
  .naver-fin-title {
    font-size: 1.06rem;
    font-weight: 800;
    color: #111827;
  }
  .naver-fin-sub {
    font-size: 0.82rem;
    color: #64748B;
  }
  .naver-fin-scroll {
    width: 100%;
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
    padding: 0;
    margin: 0;
    border: 1px solid #D5DCE4;
    border-radius: 6px;
    background: #FFFFFF;
  }
  table.naver-classic-tbl {
    width: 100%;
    min-width: 740px;
    border-collapse: separate;
    border-spacing: 0;
    font-size: 12.5px;
    font-family: 'Malgun Gothic', 'Dotum', 'Apple SD Gothic Neo', 'Noto Sans KR', sans-serif;
    color: #222222;
    background: #FFFFFF;
  }
  table.naver-classic-tbl th,
  table.naver-classic-tbl td {
    border-right: 1px solid #E1E5EB;
    border-bottom: 1px solid #E1E5EB;
    padding: 6px 8px;
    white-space: nowrap;
    background: #FFFFFF;
  }
  table.naver-classic-tbl tr th:last-child,
  table.naver-classic-tbl tr td:last-child {
    border-right: none;
  }
  table.naver-classic-tbl tbody tr:last-child th,
  table.naver-classic-tbl tbody tr:last-child td {
    border-bottom: none;
  }
  table.naver-classic-tbl thead tr.grp-row th {
    background: #F7F9FB;
    color: #333333;
    font-weight: 700;
    text-align: center;
    border-top: 2px solid #8892A0;
    padding: 7px 8px;
  }
  table.naver-classic-tbl thead tr.period-row th {
    background: #FBFCFD;
    color: #333333;
    font-weight: 700;
    text-align: center;
    font-size: 12px;
  }
  table.naver-classic-tbl thead tr.ifrs-row th {
    background: #FFFFFF;
    color: #D9531E;
    font-weight: 700;
    text-align: center;
    font-size: 11px;
    line-height: 1.25;
    padding: 5px 4px;
    border-bottom: 1.5px solid #C8D0DA;
  }
  table.naver-classic-tbl th.sticky-corner {
    position: sticky;
    left: 0;
    z-index: 6;
    background: #F7F9FB !important;
    min-width: 112px;
    width: 112px;
    border-right: 2px solid #CBD5E1 !important;
    border-bottom: 1.5px solid #C8D0DA !important;
    box-shadow: 2px 0 4px rgba(15, 23, 42, 0.06);
  }
  table.naver-classic-tbl th.est-col,
  table.naver-classic-tbl td.est-col {
    background: #F4FAF5 !important;
  }
  table.naver-classic-tbl th.est-col .est-tag {
    color: #1B873F;
    font-weight: 800;
  }
  table.naver-classic-tbl th.split-left,
  table.naver-classic-tbl td.split-left {
    border-left: 2px solid #BAC4D0 !important;
  }
  table.naver-classic-tbl tbody th.metric-name {
    position: sticky;
    left: 0;
    z-index: 4;
    background: #F8FAFC !important;
    text-align: left;
    font-weight: 700;
    color: #1E293B;
    padding: 6px 8px 6px 10px;
    min-width: 112px;
    width: 112px;
    border-right: 2px solid #CBD5E1 !important;
    box-shadow: 2px 0 4px rgba(15, 23, 42, 0.06);
  }
  table.naver-classic-tbl tbody td {
    text-align: right;
    font-variant-numeric: tabular-nums;
    color: #222222;
    position: relative;
    z-index: 1;
  }
  table.naver-classic-tbl tbody tr:hover td {
    background: #F8FAFC !important;
  }
  table.naver-classic-tbl tbody tr:hover th.metric-name {
    background: #EEF2F7 !important;
  }
  table.naver-classic-tbl tbody tr.sep-row td,
  table.naver-classic-tbl tbody tr.sep-row th {
    border-top: 1.5px solid #CFD6DF;
  }
  table.naver-classic-tbl td.neg-val {
    color: #1763B6;
  }
  @media (max-width: 640px) {
    .naver-fin-wrap {
      padding: 10px 8px;
    }
    table.naver-classic-tbl {
      min-width: 660px;
      font-size: 11.5px;
    }
    table.naver-classic-tbl th,
    table.naver-classic-tbl td {
      padding: 5px 6px;
    }
    table.naver-classic-tbl th.sticky-corner,
    table.naver-classic-tbl tbody th.metric-name {
      min-width: 98px;
      width: 98px;
      padding-left: 7px;
      font-size: 11px;
    }
  }

  @media (max-width: 768px) {
    .val-grid {
      grid-template-columns: repeat(2, 1fr) !important;
    }
    .rt-price {
      font-size: 1.4rem !important;
    }
  }

  @media (max-width: 768px) {
    .mkt-grid {
      grid-template-columns: 1fr !important;
    }
    .section-sub {
      margin-left: 0 !important;
      width: 100%;
    }
    .hero-banner h1 {
      font-size: 1.32rem !important;
    }
    .section-title {
      font-size: 1.1rem !important;
    }
  }
</style>
""", unsafe_allow_html=True)

HTTP_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8",
}

# =========================================================
# 업종 대표 ETF 목록 (날짜별 강세 업종 분석용 — 네이버 fchart / yfinance)
# =========================================================
KR_SECTOR_ETFS = [
    ("반도체", "091160", "KODEX 반도체"),
    ("조선", "466920", "SOL 조선TOP3플러스"),
    ("방산", "449450", "PLUS K방산"),
    ("중공업", "139230", "TIGER 200 중공업"),
    ("기계장비", "102960", "KODEX 기계장비"),
    ("2차전지", "305720", "KODEX 2차전지산업"),
    ("바이오", "244580", "KODEX 바이오"),
    ("자동차", "091180", "KODEX 자동차"),
    ("은행", "091170", "KODEX 은행"),
    ("증권", "102970", "KODEX 증권"),
    ("소프트웨어/IT", "157490", "TIGER 소프트웨어"),
    ("화장품", "228790", "TIGER 화장품"),
    ("철강", "117680", "KODEX 철강"),
    ("에너지화학", "117460", "KODEX 에너지화학"),
    ("건설", "117700", "KODEX 건설"),
    ("운송", "140710", "KODEX 운송"),
    ("미디어/엔터", "228810", "TIGER 미디어컨텐츠"),
]

US_SECTOR_ETFS = [
    ("반도체", "SOXX", "iShares Semiconductor"),
    ("기술(IT)", "XLK", "Technology Select"),
    ("커뮤니케이션", "XLC", "Communication Services"),
    ("금융", "XLF", "Financial Select"),
    ("산업재", "XLI", "Industrial Select"),
    ("헬스케어", "XLV", "Health Care Select"),
    ("임의소비재", "XLY", "Consumer Discretionary"),
    ("필수소비재", "XLP", "Consumer Staples"),
    ("에너지", "XLE", "Energy Select"),
    ("유틸리티", "XLU", "Utilities Select"),
    ("소재", "XLB", "Materials Select"),
    ("부동산", "XLRE", "Real Estate Select"),
]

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

# 해외 클라우드 IP 제한 시에도 최대 80개까지 스캔 가능한 국내 대표 주도주 확장 풀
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
    ("012330", "현대모비스", "KOSPI"), ("006400", "삼성SDI", "KOSPI"),
    ("051910", "LG화학", "KOSPI"), ("066570", "LG전자", "KOSPI"),
    ("009150", "삼성전기", "KOSPI"), ("028260", "삼성물산", "KOSPI"),
    ("032830", "삼성생명", "KOSPI"), ("000810", "삼성화재", "KOSPI"),
    ("138040", "메리츠금융지주", "KOSPI"), ("316140", "우리금융지주", "KOSPI"),
    ("003550", "LG", "KOSPI"), ("034730", "SK", "KOSPI"),
    ("096770", "SK이노베이션", "KOSPI"), ("017670", "SK텔레콤", "KOSPI"),
    ("030200", "KT", "KOSPI"), ("015760", "한국전력", "KOSPI"),
    ("003490", "대한항공", "KOSPI"), ("011200", "HMM", "KOSPI"),
    ("000720", "현대건설", "KOSPI"), ("047810", "한국항공우주", "KOSPI"),
    ("272210", "한화시스템", "KOSPI"), ("009830", "한화솔루션", "KOSPI"),
    ("000100", "유한양행", "KOSPI"), ("128940", "한미약품", "KOSPI"),
    ("326030", "SK바이오팜", "KOSPI"), ("090430", "아모레퍼시픽", "KOSPI"),
    ("278470", "에이피알", "KOSPI"), ("003230", "삼양식품", "KOSPI"),
    ("352820", "하이브", "KOSPI"), ("036570", "엔씨소프트", "KOSPI"),
    ("006800", "미래에셋증권", "KOSPI"), ("071050", "한국금융지주", "KOSPI"),
    ("005940", "NH투자증권", "KOSPI"), ("039490", "키움증권", "KOSPI"),
    ("196170", "알테오젠", "KOSDAQ"), ("247540", "에코프로비엠", "KOSDAQ"),
    ("086520", "에코프로", "KOSDAQ"), ("277810", "레인보우로보틱스", "KOSDAQ"),
    ("141080", "리가켐바이오", "KOSDAQ"), ("000250", "삼천당제약", "KOSDAQ"),
    ("058470", "리노공업", "KOSDAQ"), ("214150", "클래시스", "KOSDAQ"),
    ("214450", "파마리서치", "KOSDAQ"), ("028300", "HLB", "KOSDAQ"),
    ("403870", "HPSP", "KOSDAQ"), ("039030", "이오테크닉스", "KOSDAQ"),
    ("087010", "펩트론", "KOSDAQ"), ("298380", "에이비엘바이오", "KOSDAQ"),
    ("035900", "JYP Ent.", "KOSDAQ"), ("041510", "에스엠", "KOSDAQ"),
    ("263750", "펄어비스", "KOSDAQ"), ("067310", "하나마이크론", "KOSDAQ"),
    ("095340", "ISC", "KOSDAQ"), ("005290", "동진쎄미켐", "KOSDAQ"),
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
    ("HWM", "Howmet Aerospace", "USA"), ("ORCL", "Oracle", "USA"), ("IBM", "IBM", "USA"),
    ("QCOM", "Qualcomm", "USA"), ("MU", "Micron", "USA"),
]

ETF_ETN_KEYWORDS = (
    "KODEX", "TIGER", "ACE", "RISE", "SOL", "PLUS", "HANARO", "KOSEF",
    "KIWOOM", "TIMEFOLIO", "WOORI", "KBSTAR", "ARIRANG", "BNK", "1Q",
    "FOCUS", "ETN", "스팩", "SPAC", "리츠", "인프라", "인버스",
    "레버리지", "선물", "채권", "국고채", "머니마켓", "CD금리", "KOFR",
    "액티브", "트레져", "마이다스",
)


# =========================================================
# 한국식 숫자 포맷 (2.9M / 500k 영문 표기 완전 제거)
# =========================================================
def fmt_price(val: float, currency: str) -> str:
    if pd.isna(val):
        return "-"
    return f"{val:,.0f}" if currency == "원" else f"{val:,.2f}"


def fmt_kr_vol(val: float, is_kr_index: bool = False) -> str:
    if pd.isna(val) or val <= 0:
        return "0"
    v = float(val)
    if is_kr_index:
        v = v * 1000.0
    if v >= 1e8:
        return f"{v / 1e8:.2f}억"
    if v >= 1e4:
        man = v / 1e4
        return f"{man:,.0f}만" if man >= 100 else f"{man:,.1f}만"
    return f"{v:,.0f}"


def make_kr_vol_ticks(max_val: float, is_kr_index: bool = False):
    if pd.isna(max_val) or max_val <= 0:
        return [0], ["0"]
    raw_step = max_val / 4.0
    mag = 10 ** np.floor(np.log10(raw_step))
    norm = raw_step / mag
    if norm <= 1.5:
        step = 1.0 * mag
    elif norm <= 3.0:
        step = 2.0 * mag
    elif norm <= 7.0:
        step = 5.0 * mag
    else:
        step = 10.0 * mag

    tickvals = []
    cur = 0.0
    while cur <= max_val * 1.12 and len(tickvals) < 6:
        tickvals.append(cur)
        cur += step
    ticktext = [fmt_kr_vol(v, is_kr_index=is_kr_index) for v in tickvals]
    return tickvals, ticktext


def is_clean_kr_stock(code: str, name: str) -> bool:
    if not re.match(r"^\d{6}$", code):
        return False
    upper_name = name.upper()
    for kw in ETF_ETN_KEYWORDS:
        if kw in upper_name:
            return False
    if (not code.endswith("0")) and re.search(r"(\d*우[BC]?|\(전환\))$", name):
        return False
    return True


# =========================================================
# 1. KRX 전종목(코스피·코스닥) 시가총액·거래대금 수집 엔진
#    (1순위: KRX 공식 전종목 시세 -> 2순위: 네이버 모바일 JSON 다중페이지 -> 3순위: 내장 80종목 백업)
# =========================================================
def _parse_num_str(val) -> float:
    if val is None:
        return 0.0
    s = str(val).replace(",", "").replace("+", "").strip()
    if not s or s == "-":
        return 0.0
    try:
        return float(s)
    except ValueError:
        return 0.0


def _parse_kr_jo_eok(text: str) -> float:
    """'342조 1,234억' 또는 '5,432억' 문자열을 억원 단위 float로 변환"""
    if not text:
        return 0.0
    s = str(text).replace(",", "").strip()
    total_eok = 0.0
    m_jo = re.search(r"(\d+(?:\.\d+)?)\s*조", s)
    if m_jo:
        total_eok += float(m_jo.group(1)) * 10000.0
    m_eok = re.search(r"(\d+(?:\.\d+)?)\s*억", s)
    if m_eok:
        total_eok += float(m_eok.group(1))
    if total_eok == 0.0:
        # 순수 숫자 문자열인 경우 (네이버 모바일 marketValue 기본 억원 단위)
        v = _parse_num_str(s)
        if v > 0:
            total_eok = v
    return total_eok


def _parse_krx_outblock(rows: list) -> pd.DataFrame:
    """KRX MDCSTAT01501 OutBlock_1 JSON 리스트 -> 정제된 코스피·코스닥 전종목 DataFrame"""
    parsed = []
    seen = set()
    for row in rows:
        code = str(row.get("ISU_SRT_CD", "")).strip()
        name = str(row.get("ISU_ABBRV", "")).strip()
        mkt_raw = str(row.get("MKT_NM", "")).strip().upper()

        if mkt_raw.startswith("KOSDAQ"):
            mkt = "KOSDAQ"
        elif mkt_raw == "KOSPI":
            mkt = "KOSPI"
        else:
            continue  # KONEX 등 제외

        if not code or not name or code in seen:
            continue
        if not is_clean_kr_stock(code, name):
            continue

        close_p = _parse_num_str(row.get("TDD_CLSPRC"))
        fluc_rt = _parse_num_str(row.get("FLUC_RT"))
        vol = _parse_num_str(row.get("ACC_TRDVOL"))
        trdval_krw = _parse_num_str(row.get("ACC_TRDVAL"))
        mktcap_krw = _parse_num_str(row.get("MKTCAP"))

        if close_p <= 0 or mktcap_krw <= 0:
            continue

        seen.add(code)
        parsed.append({
            "code": code,
            "name": name,
            "market": mkt,
            "close": close_p,
            "fluc_rt": fluc_rt,
            "volume": vol,
            "trdval_eok": round(trdval_krw / 1e8, 1),
            "mktcap_eok": round(mktcap_krw / 1e8, 1),
        })

    if not parsed:
        return pd.DataFrame()
    return pd.DataFrame(parsed)


@st.cache_data(ttl=1800)
def fetch_krx_all_market_snapshot(target_date_yyyymmdd: str = "") -> tuple:
    """
    KRX 정보데이터시스템(data.krx.co.kr)에서 코스피·코스닥 전종목(약 2,500개)의
    당일 종가 · 시가총액(억) · 거래대금(억) · 등락률을 한 번에 수집.
    Returns: (df, used_date_str, error_msg)
    """
    if target_date_yyyymmdd and re.match(r"^\d{8}$", target_date_yyyymmdd):
        base_dt = datetime.strptime(target_date_yyyymmdd, "%Y%m%d")
    else:
        base_dt = datetime.now()

    sess = requests.Session()
    base_headers = {
        "User-Agent": HTTP_HEADERS["User-Agent"],
        "Accept": "application/json, text/javascript, */*; q=0.01",
        "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8",
        "X-Requested-With": "XMLHttpRequest",
        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
    }

    endpoints = [
        ("https://data.krx.co.kr", "https://data.krx.co.kr/comm/bldAttendant/getJsonData.cmd"),
        ("http://data.krx.co.kr", "http://data.krx.co.kr/comm/bldAttendant/getJsonData.cmd"),
    ]
    errors = []

    for origin, api_url in endpoints:
        headers = dict(base_headers)
        headers["Origin"] = origin
        headers["Referer"] = f"{origin}/contents/MDC/MDI/mdiLoader/index.cmd?menuId=MDC0201020101"

        # 세션 쿠키 선획득 시도 (실패해도 본 요청 계속 진행)
        try:
            sess.get(headers["Referer"], headers={"User-Agent": HTTP_HEADERS["User-Agent"]}, timeout=4)
        except Exception:
            pass

        for back_days in range(0, 7):
            cand_dt = base_dt - timedelta(days=back_days)
            if cand_dt.weekday() >= 5:  # 토·일 건너뜀
                continue
            trd_dd = cand_dt.strftime("%Y%m%d")
            payload = {
                "bld": "dbms/MDC/STAT/standard/MDCSTAT01501",
                "locale": "ko_KR",
                "mktId": "ALL",
                "trdDd": trd_dd,
                "share": "1",
                "money": "1",
                "csvxls_isNo": "false",
            }
            try:
                resp = sess.post(api_url, data=payload, headers=headers, timeout=8)
                resp.raise_for_status()
                data = resp.json()
                out_block = data.get("OutBlock_1", []) if isinstance(data, dict) else []
                df_krx = _parse_krx_outblock(out_block)
                # 실제 거래대금이 채워진 유효 영업일인지 확인
                if len(df_krx) >= 500 and float(df_krx["trdval_eok"].sum()) > 1000:
                    fmt_date = f"{trd_dd[:4]}-{trd_dd[4:6]}-{trd_dd[6:]}"
                    return df_krx, fmt_date, ""
            except Exception as e:
                errors.append(f"KRX({origin[:5]}/{trd_dd}): {type(e).__name__}")
                break  # 연결/차단 오류면 다음 프로토콜로 전환

    return pd.DataFrame(), "", "; ".join(errors[:2]) or "KRX 응답 없음"


def _fetch_naver_mobile_rich_snapshot(market_scope: str = "ALL") -> tuple:
    """
    2순위 백업: 네이버 모바일 JSON API 다중 페이지(코스피·코스닥 각 상위 200종목) 수집.
    시가총액(억)과 거래대금(억 = 종가×거래량/1억)을 함께 계산해 KRX와 동일 구조의 DataFrame 반환.
    """
    markets = ["KOSPI", "KOSDAQ"] if market_scope == "ALL" else [market_scope]
    headers = dict(HTTP_HEADERS)
    headers["Referer"] = "https://m.stock.naver.com/"
    rows_map = {}
    errors = []

    for mkt in markets:
        for ep, pages in [("marketValue", [1, 2]), ("quantTop", [1]), ("up", [1])]:
            for pg in pages:
                url = f"https://m.stock.naver.com/api/stocks/{ep}/{mkt}"
                try:
                    resp = requests.get(url, params={"page": pg, "pageSize": 100}, headers=headers, timeout=6)
                    resp.raise_for_status()
                    data = resp.json()
                    stocks = data.get("stocks", []) if isinstance(data, dict) else []
                    for s in stocks:
                        code = str(s.get("itemCode", "")).strip()
                        name = str(s.get("stockName", "")).strip()
                        if not code or not name or not is_clean_kr_stock(code, name):
                            continue
                        close_p = _parse_num_str(s.get("closePrice"))
                        fluc_rt = _parse_num_str(s.get("fluctuationsRatio"))
                        vol = _parse_num_str(s.get("accumulatedTradingVolume"))
                        mktcap_eok = _parse_kr_jo_eok(s.get("marketValueHangeul") or s.get("marketValue"))
                        # 거래대금(억) = 종가 × 거래량 / 1억 (단위 혼동 원천 차단)
                        trdval_eok = round((close_p * vol) / 1e8, 1) if (close_p > 0 and vol > 0) else 0.0
                        if code not in rows_map:
                            rows_map[code] = {
                                "code": code,
                                "name": name,
                                "market": mkt,
                                "close": close_p,
                                "fluc_rt": fluc_rt,
                                "volume": vol,
                                "trdval_eok": trdval_eok,
                                "mktcap_eok": round(mktcap_eok, 1),
                            }
                except Exception as e:
                    errors.append(f"모바일API({ep}/{mkt}): {type(e).__name__}")

    if not rows_map:
        return pd.DataFrame(), "; ".join(errors[:2]) or "네이버 모바일 API 응답 없음"
    return pd.DataFrame(list(rows_map.values())), ""


def _filter_and_rank_universe(
    df_all: pd.DataFrame,
    mode: str,
    market_scope: str,
    min_mktcap_eok: int,
    min_trdval_eok: int,
    max_count: int,
) -> tuple:
    """
    전종목 DataFrame에서 시장·시총·거래대금 필터링 후 선택 기준(mode) 상위 max_count개 추출.
    Returns: (selected_df, total_in_scope, filtered_count, relaxed_note)
    """
    sub = df_all.copy()
    if market_scope in ("KOSPI", "KOSDAQ"):
        sub = sub[sub["market"] == market_scope].copy()

    total_in_scope = len(sub)
    relaxed_note = ""

    # 최소 시총 · 최소 거래대금 필터
    filtered = sub[
        (sub["mktcap_eok"] >= float(min_mktcap_eok))
        & (sub["trdval_eok"] >= float(min_trdval_eok))
    ].copy()

    # 조건이 너무 빡빡해 통과 종목이 0개일 때만 기준을 자동 완화
    if len(filtered) == 0 and len(sub) > 0:
        filtered = sub[sub["mktcap_eok"] >= float(min_mktcap_eok) * 0.5].copy()
        if len(filtered) == 0:
            filtered = sub.copy()
        relaxed_note = "설정한 시총·거래대금 기준을 통과한 종목이 없어 필터를 자동 완화했습니다."

    filtered_count = len(filtered)

    if mode == "거래대금상위":
        ranked = filtered.sort_values(by=["trdval_eok", "mktcap_eok"], ascending=[False, False])
    elif mode == "시가총액상위":
        ranked = filtered.sort_values(by=["mktcap_eok", "trdval_eok"], ascending=[False, False])
    elif mode == "시총+거래대금복합":
        filtered["rank_cap"] = filtered["mktcap_eok"].rank(ascending=False, method="min")
        filtered["rank_val"] = filtered["trdval_eok"].rank(ascending=False, method="min")
        filtered["rank_mix"] = filtered["rank_cap"] + filtered["rank_val"]
        ranked = filtered.sort_values(by=["rank_mix", "trdval_eok"], ascending=[True, False])
    else:  # 상승률상위
        ranked = filtered.sort_values(by=["fluc_rt", "trdval_eok"], ascending=[False, False])

    return ranked.head(max_count).reset_index(drop=True), total_in_scope, filtered_count, relaxed_note


@st.cache_data(ttl=1800)
def fetch_kr_auto_universe(
    mode: str,
    market_scope: str = "ALL",
    min_mktcap_eok: int = 3000,
    min_trdval_eok: int = 100,
    max_count: int = 50,
    target_date: str = "",
) -> tuple:
    """
    코스피·코스닥 전체 중 시총·거래대금 상위 종목 자동 수집.
    Returns: (items, meta_dict)
      items: list of (code, name, market, mktcap_eok, trdval_eok)
      meta_dict: {"source_label", "tier", "total_universe", "filtered_count", "trd_dd", "warn_reason", "relaxed_note", "preview_df"}
    """
    trd_dd_clean = target_date.replace("-", "") if target_date else ""
    scope_txt = "코스피·코스닥 전체" if market_scope == "ALL" else market_scope

    # 1순위: KRX 한국거래소 공식 전종목 시세 (약 2,500종목 전체)
    df_krx, used_dd, krx_err = fetch_krx_all_market_snapshot(trd_dd_clean)
    if not df_krx.empty:
        sel_df, tot_n, flt_n, relax_note = _filter_and_rank_universe(
            df_krx, mode, market_scope, min_mktcap_eok, min_trdval_eok, max_count
        )
        items = [
            (r["code"], r["name"], r["market"], float(r["mktcap_eok"]), float(r["trdval_eok"]))
            for _, r in sel_df.iterrows()
        ]
        return items, {
            "source_label": f"KRX 한국거래소 공식 전종목 시세 ({scope_txt} {tot_n:,}개 중 필터 통과 {flt_n:,}개 → 상위 {len(items)}개)",
            "tier": "KRX",
            "total_universe": tot_n,
            "filtered_count": flt_n,
            "trd_dd": used_dd,
            "warn_reason": "",
            "relaxed_note": relax_note,
            "preview_df": sel_df,
        }

    # 2순위: 네이버 모바일 JSON 다중 페이지 수집 (코스피·코스닥 시총·거래 상위 약 400~600종목 풀)
    df_nav, nav_err = _fetch_naver_mobile_rich_snapshot(market_scope=market_scope)
    if len(df_nav) >= 15:
        sel_df, tot_n, flt_n, relax_note = _filter_and_rank_universe(
            df_nav, mode, market_scope, min_mktcap_eok, min_trdval_eok, max_count
        )
        items = [
            (r["code"], r["name"], r["market"], float(r["mktcap_eok"]), float(r["trdval_eok"]))
            for _, r in sel_df.iterrows()
        ]
        return items, {
            "source_label": f"네이버 모바일 API 시총·거래 상위 풀 ({scope_txt} {tot_n:,}개 수집 · 필터 통과 {flt_n:,}개 → 상위 {len(items)}개)",
            "tier": "NAVER_MOBILE",
            "total_universe": tot_n,
            "filtered_count": flt_n,
            "trd_dd": target_date,
            "warn_reason": f"KRX 서버 접속 지연/제한({krx_err})으로 네이버 모바일 실시간 시총·거래대금 상위 풀로 대체 수집했습니다.",
            "relaxed_note": relax_note,
            "preview_df": sel_df,
        }

    # 3순위: 내장 80개 대표 주도주 백업 풀
    fb_pool = [x for x in KR_FALLBACK_POOL if market_scope == "ALL" or x[2] == market_scope][:max_count]
    items = [(c, n, m, 0.0, 0.0) for c, n, m in fb_pool]
    return items, {
        "source_label": f"내장 국내 대표 주도주 풀 (자동 백업 · {len(items)}개)",
        "tier": "FALLBACK",
        "total_universe": len(fb_pool),
        "filtered_count": len(fb_pool),
        "trd_dd": target_date,
        "warn_reason": f"KRX({krx_err}) 및 네이버 모바일({nav_err}) 랭킹 접속이 제한되어 내장 대표 주도주 풀로 분석했습니다.",
        "relaxed_note": "",
        "preview_df": pd.DataFrame(),
    }


def _clean_html(raw: str) -> str:
    """Markdown이 4칸 들여쓰기+빈 줄을 코드블록으로 오인하지 않도록 모든 줄의 선행 공백과 빈 줄 제거"""
    return "\n".join(line.strip() for line in raw.splitlines() if line.strip())


def render_section_header(num: int, title: str, subtitle: str = ""):
    sub_html = f'<span class="section-sub">{subtitle}</span>' if subtitle else ""
    st.markdown(
        _clean_html(f"""
        <div class="section-bar">
          <span class="section-num">{num}</span>
          <span class="section-title">{title}</span>
          {sub_html}
        </div>
        """),
        unsafe_allow_html=True,
    )


def render_naver_chart_summary_bar(df: pd.DataFrame, currency: str, is_kr_index: bool = False):
    latest = df.iloc[-1]
    pct = float(latest["PctChange"] * 100) if pd.notna(latest["PctChange"]) else 0.0
    cls_ud = "naver-up" if pct >= 0 else "naver-dn"
    sign_tri = "▲" if pct > 0 else ("▼" if pct < 0 else "-")

    p_close = f"{latest['Close']:,.2f}" if is_kr_index else f"{fmt_price(latest['Close'], currency)} {currency}"
    p_ma20 = f"{latest['MA20']:,.2f}" if is_kr_index else fmt_price(latest["MA20"], currency)
    p_ma50 = f"{latest['MA50']:,.2f}" if is_kr_index else fmt_price(latest["MA50"], currency)
    p_ma200 = f"{latest['MA200']:,.2f}" if is_kr_index else fmt_price(latest["MA200"], currency)
    vol_txt = fmt_kr_vol(latest["Volume"], is_kr_index=is_kr_index)
    vol_ratio_pct = float(latest["VolRatio"] * 100) if pd.notna(latest["VolRatio"]) else 0.0

    st.markdown(
        f"""
        <div class="naver-chart-bar">
          <span class="naver-price-big">{p_close}</span>
          <span class="{cls_ud}">{sign_tri} {pct:+.2f}%</span>
          <span class="ma-pill"><span class="dot" style="background:#03C75A"></span>20일선 {p_ma20}</span>
          <span class="ma-pill"><span class="dot" style="background:#F59E0B"></span>50일선 {p_ma50}</span>
          <span class="ma-pill"><span class="dot" style="background:#8B5CF6"></span>200일선 {p_ma200}</span>
          <span class="ma-pill">거래량 {vol_txt}주 (평균比 {vol_ratio_pct:.0f}%)</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# 2. 한글 종목명 -> 코드 검색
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
# 3. 실제 주가 데이터 수집 (국내: 네이버 증권 우선 / 미국: yfinance)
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
            if len(df) >= 40:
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
# 3-B. 실시간 시세 · PER · 시가배당률 · 구 네이버 기업실적분석 엔진 (v8 신규)
# =========================================================
CLASSIC_FIN_ROWS = [
    ("매출액(억원)", ["매출액"]),
    ("영업이익(억원)", ["영업이익"]),
    ("당기순이익(억원)", ["당기순이익"]),
    ("영업이익률(%)", ["영업이익률"]),
    ("순이익률(%)", ["순이익률"]),
    ("ROE(%)", ["ROE(지배주주)", "ROE"]),
    ("부채비율(%)", ["부채비율"]),
    ("당좌비율(%)", ["당좌비율"]),
    ("유보율(%)", ["유보율"]),
    ("EPS(원)", ["EPS(원)", "EPS"]),
    ("PER(배)", ["PER(배)", "PER"]),
    ("BPS(원)", ["BPS(원)", "BPS"]),
    ("PBR(배)", ["PBR(배)", "PBR"]),
    ("주당배당금(원)", ["주당배당금(원)", "주당배당금"]),
    ("시가배당률(%)", ["시가배당률(%)", "시가배당률", "배당수익률"]),
    ("배당성향(%)", ["배당성향(%)", "배당성향"]),
]

CLASSIC_SEP_LABELS = {"영업이익률(%)", "부채비율(%)", "EPS(원)", "주당배당금(원)"}


def _clean_fin_val(v) -> str:
    if v is None:
        return ""
    s = str(v).strip()
    if s in ("", "-", "N/A", "nan", "None", "null"):
        return ""
    return s


def _match_canonical_row(raw_title: str) -> str:
    """네이버 API/HTML의 다양한 행 이름을 구 네이버 16개 표준 항목명으로 매핑"""
    t = re.sub(r"\s+", "", str(raw_title or "")).upper()
    t_no_paren = re.sub(r"\([^)]*\)", "", t)
    for canonical, aliases in CLASSIC_FIN_ROWS:
        c_norm = re.sub(r"\s+", "", canonical).upper()
        c_base = re.sub(r"\([^)]*\)", "", c_norm)
        if t == c_norm or t_no_paren == c_base:
            return canonical
        for al in aliases:
            a_norm = re.sub(r"\s+", "", al).upper()
            a_base = re.sub(r"\([^)]*\)", "", a_norm)
            if t == a_norm or t_no_paren == a_base:
                return canonical
    return ""


def _fmt_local_time(raw_ts: str) -> str:
    if not raw_ts:
        return ""
    s = str(raw_ts).strip()
    # e.g. 2026-12-21T09:15:30+09:00 -> 2026-12-21 09:15:30
    m = re.match(r"^(\d{4}-\d{2}-\d{2})[T ](\d{2}:\d{2}(?::\d{2})?)", s)
    if m:
        return f"{m.group(1)} {m.group(2)}"
    return s[:19]


def _extract_naver_mobile_fin_side(data: dict, max_cols: int = 4) -> tuple:
    """
    m.stock.naver.com/api/stock/{code}/finance/{annual|quarter} JSON 파싱.
    Returns: (cols_meta_list, row_values_dict, ifrs_label)
      cols_meta_list: [{"key", "title", "is_est"}]
      row_values_dict: {canonical_row_name: {key: value_str}}
    """
    fin_info = data.get("financeInfo", {}) if isinstance(data, dict) else {}
    tr_list = fin_info.get("trTitleList", []) or []
    row_list = fin_info.get("rowList", []) or []
    if not tr_list or not row_list:
        return [], {}, "IFRS 연결"

    # 연결/별도 라벨 확인
    fin_type_raw = str(
        fin_info.get("financeType", "")
        or fin_info.get("title", "")
        or data.get("financeType", "")
    )
    ifrs_label = "IFRS 별도" if "별도" in fin_type_raw else "IFRS 연결"

    cols_all = []
    for col in tr_list:
        key = str(col.get("key", "")).strip()
        title = str(col.get("title", key)).strip()
        is_est = str(col.get("isConsensus", "N")).upper() == "Y" or "(E)" in title.upper()
        title = re.sub(r"\s*\(E\)\s*", "", title, flags=re.I).strip().rstrip(".")
        if key:
            cols_all.append({"key": key, "title": title, "is_est": is_est})

    # 예전 네이버금융처럼 최근 실적 + 가장 가까운 (E) 추정치 1개 포함해 max_cols개 선택
    actuals = [c for c in cols_all if not c["is_est"]]
    ests = [c for c in cols_all if c["is_est"]]
    if ests and len(actuals) >= max_cols - 1:
        selected = actuals[-(max_cols - 1):] + [ests[0]]
    else:
        selected = cols_all[-max_cols:]

    sel_keys = {c["key"] for c in selected}
    row_values = {}
    for row in row_list:
        canon = _match_canonical_row(row.get("title", ""))
        if not canon:
            continue
        col_map = row.get("columns", {}) or {}
        vals = {}
        for k in sel_keys:
            cell = col_map.get(k, {})
            val_str = cell.get("value", "") if isinstance(cell, dict) else cell
            vals[k] = _clean_fin_val(val_str)
        row_values[canon] = vals

    return selected, row_values, ifrs_label


def _parse_pc_cop_analysis_html(html_text: str) -> dict:
    """2순위 백업: 네이버 PC 금융(finance.naver.com/item/main.naver) 구 기업실적분석 HTML 직접 파싱"""
    m_sec = re.search(r'<div[^>]*class="[^"]*cop_analysis[^"]*"[^>]*>(.*?)</div>\s*</div>', html_text, re.S)
    search_html = m_sec.group(1) if m_sec else html_text
    m_tbl = re.search(r'<table[^>]*class="[^"]*tb_type1_ifrs[^"]*"[^>]*>.*?</table>', search_html, re.S)
    if not m_tbl:
        return {}

    try:
        # thousands=None 으로 쉼표가 붙은 '606,551' 원문 문자열을 그대로 보존
        dfs = pd.read_html(io.StringIO(m_tbl.group(0)), thousands=None)
        if not dfs:
            return {}
        tbl = dfs[0]
    except Exception:
        return {}

    if tbl.empty or tbl.shape[1] < 3:
        return {}

    annual_cols = []
    quarter_cols = []
    col_indices_ann = []
    col_indices_qtr = []
    ifrs_label = "IFRS 연결"

    for c_idx in range(1, tbl.shape[1]):
        col_spec = tbl.columns[c_idx]
        parts = [str(x).strip() for x in (col_spec if isinstance(col_spec, tuple) else (col_spec,))]
        grp = parts[0] if len(parts) >= 1 else ""
        period_raw = parts[1] if len(parts) >= 2 else parts[0]
        sub_ifrs = parts[2] if len(parts) >= 3 else ""
        if "별도" in sub_ifrs:
            ifrs_label = "IFRS 별도"

        is_est = "(E)" in period_raw.upper()
        p_clean = re.sub(r"\s*\(E\)\s*", "", period_raw, flags=re.I).strip().rstrip(".")
        if not re.search(r"\d{4}\.\d{2}", p_clean):
            continue
        p_match = re.search(r"\d{4}\.\d{2}", p_clean)
        p_clean = p_match.group(0)
        key = f"c{c_idx}"
        meta = {"key": key, "title": p_clean, "is_est": is_est}
        if "분기" in grp:
            quarter_cols.append(meta)
            col_indices_qtr.append((key, c_idx))
        else:
            annual_cols.append(meta)
            col_indices_ann.append((key, c_idx))

    if not annual_cols and not quarter_cols:
        return {}

    ann_rows = {}
    qtr_rows = {}
    for r_idx in range(len(tbl)):
        canon = _match_canonical_row(tbl.iloc[r_idx, 0])
        if not canon:
            continue
        ann_rows[canon] = {k: _clean_fin_val(tbl.iloc[r_idx, ci]) for k, ci in col_indices_ann}
        qtr_rows[canon] = {k: _clean_fin_val(tbl.iloc[r_idx, ci]) for k, ci in col_indices_qtr}

    return {
        "annual_cols": annual_cols[:4],
        "quarter_cols": quarter_cols[:6],
        "annual_rows": ann_rows,
        "quarter_rows": qtr_rows,
        "ifrs_label": ifrs_label,
        "source": "네이버 금융 (PC HTML)",
        "unit_note": "단위: 억원, 원, %, 배",
    }


@st.cache_data(ttl=30)
def fetch_kr_realtime_quote(code6: str) -> dict:
    """국내 종목 실시간 시세 조회 (30초 캐시 · polling.finance.naver.com 1순위 -> m.stock basic 2순위)"""
    # 1순위: 네이버 실시간 폴링 API
    try:
        headers = dict(HTTP_HEADERS)
        headers["Referer"] = f"https://m.stock.naver.com/domestic/stock/{code6}/total"
        resp = requests.get(
            f"https://polling.finance.naver.com/api/realtime/domestic/stock/{code6}",
            headers=headers,
            timeout=5,
        )
        resp.raise_for_status()
        data = resp.json()
        datas = data.get("datas", []) if isinstance(data, dict) else []
        if datas:
            d = datas[0]
            close_p = _parse_num_str(d.get("closePrice") or d.get("closePriceRaw"))
            chg = _parse_num_str(d.get("compareToPreviousClosePrice") or d.get("compareToPreviousClosePriceRaw"))
            fluc = _parse_num_str(d.get("fluctuationsRatio") or d.get("fluctuationsRatioRaw"))
            # 하락 코드(4/5)인데 양수로 온 경우 부호 보정
            cmp_code = str((d.get("compareToPreviousPrice") or {}).get("code", ""))
            if cmp_code in ("4", "5") and chg > 0:
                chg = -chg
            if cmp_code in ("4", "5") and fluc > 0:
                fluc = -fluc

            over = d.get("overMarketPriceInfo") or {}
            over_price = str(over.get("overPrice", "")).strip()
            over_fluc = str(over.get("fluctuationsRatio", "")).strip()
            over_status = str(over.get("overMarketStatus", "")).strip()

            return {
                "ok": close_p > 0,
                "price": close_p,
                "change": chg,
                "fluc_rt": fluc,
                "open": _parse_num_str(d.get("openPrice") or d.get("openPriceRaw")),
                "high": _parse_num_str(d.get("highPrice") or d.get("highPriceRaw")),
                "low": _parse_num_str(d.get("lowPrice") or d.get("lowPriceRaw")),
                "volume": _parse_num_str(d.get("accumulatedTradingVolume") or d.get("accumulatedTradingVolumeRaw")),
                "trdval_str": str(d.get("accumulatedTradingValue", "")).strip(),
                "market_status": str(d.get("marketStatus", "")).upper(),
                "traded_at": _fmt_local_time(d.get("localTradedAt", "")),
                "over_price": over_price,
                "over_fluc": over_fluc,
                "over_status": over_status,
                "source": "네이버 실시간 시세",
            }
    except Exception:
        pass

    # 2순위: 네이버 모바일 basic API
    try:
        headers = dict(HTTP_HEADERS)
        headers["Referer"] = "https://m.stock.naver.com/"
        resp = requests.get(f"https://m.stock.naver.com/api/stock/{code6}/basic", headers=headers, timeout=5)
        resp.raise_for_status()
        d = resp.json()
        close_p = _parse_num_str(d.get("closePrice"))
        chg = _parse_num_str(d.get("compareToPreviousClosePrice"))
        fluc = _parse_num_str(d.get("fluctuationsRatio"))
        cmp_code = str((d.get("compareToPreviousPrice") or {}).get("code", ""))
        if cmp_code in ("4", "5") and chg > 0:
            chg = -chg
        if cmp_code in ("4", "5") and fluc > 0:
            fluc = -fluc
        return {
            "ok": close_p > 0,
            "price": close_p,
            "change": chg,
            "fluc_rt": fluc,
            "open": 0.0,
            "high": 0.0,
            "low": 0.0,
            "volume": 0.0,
            "trdval_str": "",
            "market_status": str(d.get("marketStatus", "")).upper(),
            "traded_at": _fmt_local_time(d.get("localTradedAt", "")),
            "over_price": "",
            "over_fluc": "",
            "over_status": "",
            "source": "네이버 모바일 시세",
        }
    except Exception:
        return {"ok": False}


@st.cache_data(ttl=300)
def fetch_kr_valuation_info(code6: str) -> dict:
    """국내 종목 PER · 추정PER · 시가배당률 · 주당배당금 · PBR · 시가총액 · 52주 최고/최저 · 목표주가 조회"""
    out = {
        "ok": False,
        "per": "-", "cns_per": "-", "eps": "-", "cns_eps": "-",
        "pbr": "-", "bps": "-",
        "div_yield": "-", "dividend": "-",
        "market_value": "-", "foreign_rate": "-",
        "high_52w": "-", "low_52w": "-",
        "last_close": "-", "open": "-", "high": "-", "low": "-",
        "volume": "-", "trdval": "-",
        "target_price": "-", "opinion": "-",
        "source": "",
    }
    try:
        headers = dict(HTTP_HEADERS)
        headers["Referer"] = f"https://m.stock.naver.com/domestic/stock/{code6}/total"
        resp = requests.get(f"https://m.stock.naver.com/api/stock/{code6}/integration", headers=headers, timeout=6)
        resp.raise_for_status()
        data = resp.json()
        infos = {str(it.get("code", "")): str(it.get("value", "")).strip() for it in (data.get("totalInfos") or [])}
        if infos:
            out["ok"] = True
            out["per"] = infos.get("per") or "-"
            out["cns_per"] = infos.get("cnsPer") or "-"
            out["eps"] = infos.get("eps") or "-"
            out["cns_eps"] = infos.get("cnsEps") or "-"
            out["pbr"] = infos.get("pbr") or "-"
            out["bps"] = infos.get("bps") or "-"
            out["div_yield"] = infos.get("dividendYieldRatio") or "-"
            out["dividend"] = infos.get("dividend") or "-"
            out["market_value"] = infos.get("marketValue") or "-"
            out["foreign_rate"] = infos.get("foreignRate") or "-"
            out["high_52w"] = infos.get("highPriceOf52Weeks") or "-"
            out["low_52w"] = infos.get("lowPriceOf52Weeks") or "-"
            out["last_close"] = infos.get("lastClosePrice") or "-"
            out["open"] = infos.get("openPrice") or "-"
            out["high"] = infos.get("highPrice") or "-"
            out["low"] = infos.get("lowPrice") or "-"
            out["volume"] = infos.get("accumulatedTradingVolume") or "-"
            out["trdval"] = infos.get("accumulatedTradingValue") or "-"
            out["source"] = "네이버 증권 투자지표"

        cons = data.get("consensusInfo") or {}
        if isinstance(cons, dict):
            tp = str(cons.get("priceTargetMean", "")).strip()
            op = str(cons.get("recommMean", "")).strip()
            if tp and tp != "0":
                out["target_price"] = tp
            if op and op != "0":
                out["opinion"] = op
        if out["ok"]:
            return out
    except Exception:
        pass

    return out


@st.cache_data(ttl=1800)
def fetch_kr_classic_financials(code6: str) -> dict:
    """예전 네이버금융 스타일 기업실적분석 데이터 (1순위: 네이버 모바일 JSON -> 2순위: 네이버 PC HTML)"""
    headers = dict(HTTP_HEADERS)
    headers["Referer"] = f"https://m.stock.naver.com/domestic/stock/{code6}/finance/annual"

    ann_cols, ann_rows, ifrs_ann = [], {}, "IFRS 연결"
    qtr_cols, qtr_rows, ifrs_qtr = [], {}, "IFRS 연결"

    try:
        r_ann = requests.get(f"https://m.stock.naver.com/api/stock/{code6}/finance/annual", headers=headers, timeout=6)
        if r_ann.ok:
            ann_cols, ann_rows, ifrs_ann = _extract_naver_mobile_fin_side(r_ann.json(), max_cols=4)
    except Exception:
        pass

    try:
        r_qtr = requests.get(f"https://m.stock.naver.com/api/stock/{code6}/finance/quarter", headers=headers, timeout=6)
        if r_qtr.ok:
            qtr_cols, qtr_rows, ifrs_qtr = _extract_naver_mobile_fin_side(r_qtr.json(), max_cols=6)
    except Exception:
        pass

    if ann_cols or qtr_cols:
        return {
            "annual_cols": ann_cols,
            "quarter_cols": qtr_cols,
            "annual_rows": ann_rows,
            "quarter_rows": qtr_rows,
            "ifrs_label": ifrs_ann if ann_cols else ifrs_qtr,
            "source": "네이버 증권 재무 API",
            "unit_note": "단위: 억원, 원, %, 배",
        }

    # 2순위: PC HTML cop_analysis 백업
    try:
        pc_headers = dict(HTTP_HEADERS)
        pc_headers["Referer"] = "https://finance.naver.com/"
        r_pc = requests.get(f"https://finance.naver.com/item/main.naver?code={code6}", headers=pc_headers, timeout=7)
        if r_pc.ok:
            html_text = r_pc.content.decode("cp949", errors="ignore")
            parsed = _parse_pc_cop_analysis_html(html_text)
            if parsed:
                return parsed
    except Exception:
        pass

    return {}


US_CLASSIC_ROW_LABELS = {
    "매출액(억원)": "매출액(백만$)",
    "영업이익(억원)": "영업이익(백만$)",
    "당기순이익(억원)": "당기순이익(백만$)",
    "영업이익률(%)": "영업이익률(%)",
    "순이익률(%)": "순이익률(%)",
    "ROE(%)": "ROE(%)",
    "부채비율(%)": "부채비율(%)",
    "당좌비율(%)": "당좌비율(%)",
    "유보율(%)": "유보율(%)",
    "EPS(원)": "EPS($)",
    "PER(배)": "PER(배)",
    "BPS(원)": "BPS($)",
    "PBR(배)": "PBR(배)",
    "주당배당금(원)": "주당배당금($)",
    "시가배당률(%)": "시가배당률(%)",
    "배당성향(%)": "배당성향(%)",
}


@st.cache_data(ttl=86400)
def resolve_us_naver_reuters_code(ticker: str) -> str:
    """미국 티커(예: NVDA, AAPL, JPM, BRK-B) -> 네이버 해외주식 reutersCode(예: NVDA.O, JPM.N) 변환"""
    tk = str(ticker).strip().upper()
    if not tk:
        return ""

    # 1) 네이버 자동완성 API에서 정확한 reutersCode 조회
    try:
        r = requests.get(
            "https://ac.stock.naver.com/ac",
            params={"q": tk, "target": "stock"},
            headers=HTTP_HEADERS,
            timeout=5,
        )
        if r.ok:
            for it in r.json().get("items", []):
                if str(it.get("nationCode", "")).upper() != "USA":
                    continue
                rc = str(it.get("reutersCode", "") or it.get("code", "")).strip()
                base = _clean_us_code(rc)
                if base == tk and "." in rc:
                    return rc
    except Exception:
        pass

    # 2) 접미사(.O 나스닥 -> .N 뉴욕 -> .A 아멕스) 직접 탐지
    tk_variants = [tk]
    if "-" in tk:
        # BRK-B -> BRKb
        p1, p2 = tk.split("-", 1)
        tk_variants.append(f"{p1}{p2.lower()}")

    headers = dict(HTTP_HEADERS)
    headers["Referer"] = "https://m.stock.naver.com/"
    for v in tk_variants:
        for sfx in (".O", ".N", ".A", ".K"):
            cand = f"{v}{sfx}"
            try:
                resp = requests.get(f"https://api.stock.naver.com/stock/{cand}/basic", headers=headers, timeout=4)
                if resp.ok:
                    d = resp.json()
                    if isinstance(d, dict) and d.get("closePrice"):
                        return cand
            except Exception:
                continue
    return ""


def _parse_naver_world_total_infos(infos: dict, val: dict):
    """네이버 해외주식 integration totalInfos dict -> val dict 채우기"""
    if not infos:
        return
    val["per"] = infos.get("per") or val["per"]
    val["cns_per"] = infos.get("cnsPer") or val["cns_per"]
    val["eps"] = infos.get("eps") or val["eps"]
    val["cns_eps"] = infos.get("cnsEps") or val["cns_eps"]
    val["pbr"] = infos.get("pbr") or val["pbr"]
    val["bps"] = infos.get("bps") or val["bps"]
    val["div_yield"] = infos.get("dividendYieldRatio") or val["div_yield"]
    val["dividend"] = infos.get("dividend") or val["dividend"]
    val["market_value"] = infos.get("marketValue") or val["market_value"]
    val["high_52w"] = infos.get("highPriceOf52Weeks") or val["high_52w"]
    val["low_52w"] = infos.get("lowPriceOf52Weeks") or val["low_52w"]
    val["last_close"] = infos.get("lastClosePrice") or val["last_close"]
    val["open"] = infos.get("openPrice") or val["open"]
    val["high"] = infos.get("highPrice") or val["high"]
    val["low"] = infos.get("lowPrice") or val["low"]
    val["volume"] = infos.get("accumulatedTradingVolume") or val["volume"]
    val["trdval"] = infos.get("accumulatedTradingValue") or val["trdval"]


@st.cache_data(ttl=120)
def fetch_us_realtime_and_valuation(ticker: str) -> tuple:
    """
    미국 주식 실시간 시세 + PER · 시가배당률 · PBR · 시가총액
    (1순위: 네이버 해외주식 API — 클라우드 안정성 최상 / 2순위: yfinance fast_info + info)
    """
    rt = {"ok": False}
    val = {
        "ok": False,
        "per": "-", "cns_per": "-", "eps": "-", "cns_eps": "-",
        "pbr": "-", "bps": "-",
        "div_yield": "-", "dividend": "-",
        "market_value": "-", "foreign_rate": "-",
        "high_52w": "-", "low_52w": "-",
        "last_close": "-", "open": "-", "high": "-", "low": "-",
        "volume": "-", "trdval": "-",
        "target_price": "-", "opinion": "-",
        "reuters_code": "",
        "source": "",
    }

    # --- 1순위: 네이버 해외주식 API (api.stock.naver.com) ---
    rc = resolve_us_naver_reuters_code(ticker)
    if rc:
        val["reuters_code"] = rc
        headers = dict(HTTP_HEADERS)
        headers["Referer"] = f"https://m.stock.naver.com/worldstock/stock/{rc}/total"
        try:
            r_basic = requests.get(f"https://api.stock.naver.com/stock/{rc}/basic", headers=headers, timeout=5)
            if r_basic.ok:
                d = r_basic.json()
                close_p = _parse_num_str(d.get("closePrice"))
                chg = _parse_num_str(d.get("compareToPreviousClosePrice"))
                fluc = _parse_num_str(d.get("fluctuationsRatio"))
                cmp_code = str((d.get("compareToPreviousPrice") or {}).get("code", ""))
                if cmp_code in ("4", "5") and chg > 0:
                    chg = -chg
                if cmp_code in ("4", "5") and fluc > 0:
                    fluc = -fluc

                over = d.get("overMarketPriceInfo") or {}
                over_price = str(over.get("overPrice", "")).strip()
                over_fluc = str(over.get("fluctuationsRatio", "")).strip()
                over_status = str(over.get("tradingSessionType", "") or over.get("overMarketStatus", "")).strip()

                if close_p > 0:
                    rt = {
                        "ok": True,
                        "price": close_p,
                        "change": chg,
                        "fluc_rt": fluc,
                        "open": _parse_num_str(d.get("openPrice")),
                        "high": _parse_num_str(d.get("highPrice")),
                        "low": _parse_num_str(d.get("lowPrice")),
                        "volume": _parse_num_str(d.get("accumulatedTradingVolume")),
                        "trdval_str": str(d.get("accumulatedTradingValue", "")).strip(),
                        "market_status": str(d.get("marketStatus", "")).upper(),
                        "traded_at": _fmt_local_time(d.get("localTradedAt", "")),
                        "over_price": over_price,
                        "over_fluc": over_fluc,
                        "over_status": over_status,
                        "source": "네이버 해외주식",
                    }
        except Exception:
            pass

        try:
            r_int = requests.get(f"https://api.stock.naver.com/stock/{rc}/integration", headers=headers, timeout=6)
            if r_int.ok:
                data_i = r_int.json()
                infos = {str(it.get("code", "")): str(it.get("value", "")).strip() for it in (data_i.get("totalInfos") or [])}
                if infos:
                    _parse_naver_world_total_infos(infos, val)
                    val["ok"] = True
                    val["source"] = "네이버 해외주식"
                cons = data_i.get("consensusInfo") or {}
                if isinstance(cons, dict):
                    tp = str(cons.get("priceTargetMean", "")).strip()
                    op = str(cons.get("recommMean", "")).strip()
                    if tp and tp != "0":
                        val["target_price"] = tp
                    if op and op != "0":
                        val["opinion"] = op
        except Exception:
            pass

    # 네이버에서 PER/시가총액이 모두 확보되었으면 즉시 반환
    if rt.get("ok") and val.get("ok") and val["per"] != "-":
        return rt, val

    # --- 2순위: yfinance (fast_info 먼저 -> info 보완) ---
    try:
        tk = yf.Ticker(ticker)
        # 2-a) fast_info (차트 API 기반이라 클라우드 IP에서도 차단률이 매우 낮음)
        try:
            fi = tk.fast_info
            lp = float(fi.get("lastPrice") or fi.get("last_price") or 0.0)
            pc = float(fi.get("previousClose") or fi.get("previous_close") or 0.0)
            if lp > 0 and not rt.get("ok"):
                chg = (lp - pc) if pc > 0 else 0.0
                fluc = (chg / pc * 100) if pc > 0 else 0.0
                rt = {
                    "ok": True,
                    "price": lp,
                    "change": chg,
                    "fluc_rt": fluc,
                    "open": float(fi.get("open") or 0.0),
                    "high": float(fi.get("dayHigh") or fi.get("day_high") or 0.0),
                    "low": float(fi.get("dayLow") or fi.get("day_low") or 0.0),
                    "volume": float(fi.get("lastVolume") or fi.get("last_volume") or 0.0),
                    "trdval_str": "",
                    "market_status": "CLOSE",
                    "traded_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "over_price": "",
                    "over_fluc": "",
                    "over_status": "",
                    "source": "Yahoo Finance",
                }
            if pc > 0 and val["last_close"] == "-":
                val["last_close"] = f"${pc:,.2f}"
            yh = fi.get("yearHigh") or fi.get("year_high")
            yl = fi.get("yearLow") or fi.get("year_low")
            if yh and val["high_52w"] == "-":
                val["high_52w"] = f"${float(yh):,.2f}"
            if yl and val["low_52w"] == "-":
                val["low_52w"] = f"${float(yl):,.2f}"
            mc = fi.get("marketCap") or fi.get("market_cap")
            if mc and val["market_value"] == "-":
                mc_f = float(mc)
                val["market_value"] = f"${mc_f / 1e12:.2f}T" if mc_f >= 1e12 else f"${mc_f / 1e9:.1f}B"
        except Exception:
            pass

        # 2-b) info (PER · 추정PER · 시가배당률 · PBR · 목표주가)
        try:
            info = tk.info or {}
            if info:
                price = info.get("currentPrice") or info.get("regularMarketPrice") or 0.0
                prev_c = info.get("previousClose") or info.get("regularMarketPreviousClose") or 0.0
                if price and not rt.get("ok"):
                    chg = (price - prev_c) if prev_c else 0.0
                    fluc = (chg / prev_c * 100) if prev_c else 0.0
                    rt = {
                        "ok": True,
                        "price": float(price),
                        "change": float(chg),
                        "fluc_rt": float(fluc),
                        "open": float(info.get("open") or info.get("regularMarketOpen") or 0.0),
                        "high": float(info.get("dayHigh") or info.get("regularMarketDayHigh") or 0.0),
                        "low": float(info.get("dayLow") or info.get("regularMarketDayLow") or 0.0),
                        "volume": float(info.get("volume") or info.get("regularMarketVolume") or 0.0),
                        "trdval_str": "",
                        "market_status": "OPEN" if str(info.get("marketState", "")).upper() == "REGULAR" else "CLOSE",
                        "traded_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
                        "over_price": "", "over_fluc": "", "over_status": "",
                        "source": "Yahoo Finance",
                    }
                t_pe = info.get("trailingPE")
                f_pe = info.get("forwardPE")
                dy = info.get("dividendYield")
                dr = info.get("dividendRate")
                if dy is not None and val["div_yield"] == "-":
                    dy_pct = dy * 100 if dy < 0.25 else dy
                    val["div_yield"] = f"{dy_pct:.2f}%"
                if dr is not None and val["dividend"] == "-":
                    val["dividend"] = f"${dr:,.2f}"
                if t_pe is not None and val["per"] == "-":
                    val["per"] = f"{t_pe:.2f}배"
                if f_pe is not None and val["cns_per"] == "-":
                    val["cns_per"] = f"{f_pe:.2f}배"
                if info.get("trailingEps") is not None and val["eps"] == "-":
                    val["eps"] = f"${info['trailingEps']:,.2f}"
                if info.get("priceToBook") is not None and val["pbr"] == "-":
                    val["pbr"] = f"{info['priceToBook']:.2f}배"
                if info.get("bookValue") is not None and val["bps"] == "-":
                    val["bps"] = f"${info['bookValue']:,.2f}"
                mcap = info.get("marketCap")
                if mcap and val["market_value"] == "-":
                    val["market_value"] = f"${mcap / 1e12:.2f}T" if mcap >= 1e12 else f"${mcap / 1e9:.1f}B"
                if info.get("fiftyTwoWeekHigh") and val["high_52w"] == "-":
                    val["high_52w"] = f"${info['fiftyTwoWeekHigh']:,.2f}"
                if info.get("fiftyTwoWeekLow") and val["low_52w"] == "-":
                    val["low_52w"] = f"${info['fiftyTwoWeekLow']:,.2f}"
                if prev_c and val["last_close"] == "-":
                    val["last_close"] = f"${prev_c:,.2f}"
                if info.get("targetMeanPrice") and val["target_price"] == "-":
                    val["target_price"] = f"${info['targetMeanPrice']:,.2f}"
                if info.get("recommendationKey") and val["opinion"] == "-":
                    val["opinion"] = str(info["recommendationKey"]).upper()
                val["ok"] = True
                if not val["source"]:
                    val["source"] = "Yahoo Finance"
        except Exception:
            pass
    except Exception:
        pass

    return rt, val


@st.cache_data(ttl=1800)
def fetch_us_classic_financials(ticker: str) -> dict:
    """
    미국 주식 기업실적분석 (구 네이버금융 버전)
    1순위: 네이버 해외주식 재무 API (api.stock.naver.com) -> 2순위: yfinance 재무제표
    """
    # --- 1순위: 네이버 해외주식 재무 API ---
    rc = resolve_us_naver_reuters_code(ticker)
    if rc:
        headers = dict(HTTP_HEADERS)
        headers["Referer"] = f"https://m.stock.naver.com/worldstock/stock/{rc}/finance/annual"
        ann_cols, ann_rows, ifrs_ann = [], {}, "US GAAP"
        qtr_cols, qtr_rows, ifrs_qtr = [], {}, "US GAAP"
        unit_hint = "단위: 백만 달러($M), $, %, 배"

        try:
            r_ann = requests.get(f"https://api.stock.naver.com/stock/{rc}/finance/annual", headers=headers, timeout=6)
            if r_ann.ok:
                j_ann = r_ann.json()
                ann_cols, ann_rows, _ = _extract_naver_mobile_fin_side(j_ann, max_cols=4)
                fi_unit = str((j_ann.get("financeInfo") or {}).get("unit", "") or "").strip()
                if fi_unit:
                    unit_hint = f"단위: {fi_unit}, $, %, 배"
        except Exception:
            pass

        try:
            r_qtr = requests.get(f"https://api.stock.naver.com/stock/{rc}/finance/quarter", headers=headers, timeout=6)
            if r_qtr.ok:
                qtr_cols, qtr_rows, _ = _extract_naver_mobile_fin_side(r_qtr.json(), max_cols=6)
        except Exception:
            pass

        if ann_cols or qtr_cols:
            # 국내 '억원/원' 행 이름을 미국용 '백만$/$' 라벨로 변환
            us_ann_rows = {US_CLASSIC_ROW_LABELS.get(k, k): v for k, v in ann_rows.items()}
            us_qtr_rows = {US_CLASSIC_ROW_LABELS.get(k, k): v for k, v in qtr_rows.items()}
            # 실제로 데이터가 존재하는 행 위주로 구 네이버 순서 유지
            ordered_us = []
            for kr_name, _ in CLASSIC_FIN_ROWS:
                us_lbl = US_CLASSIC_ROW_LABELS.get(kr_name, kr_name)
                has_val = any(us_ann_rows.get(us_lbl, {}).values()) or any(us_qtr_rows.get(us_lbl, {}).values())
                if has_val or us_lbl in ("매출액(백만$)", "영업이익(백만$)", "당기순이익(백만$)", "EPS($)", "PER(배)", "PBR(배)", "시가배당률(%)"):
                    ordered_us.append(us_lbl)
            return {
                "annual_cols": ann_cols,
                "quarter_cols": qtr_cols,
                "annual_rows": us_ann_rows,
                "quarter_rows": us_qtr_rows,
                "ifrs_label": "US GAAP",
                "source": "네이버 해외주식 재무 API",
                "unit_note": unit_hint,
                "custom_row_order": ordered_us,
                "reuters_code": rc,
            }

    # --- 2순위: yfinance 재무제표 ---
    try:
        tk = yf.Ticker(ticker)
        ann_inc = tk.financials
        qtr_inc = tk.quarterly_financials
        ann_bs = tk.balance_sheet
        qtr_bs = tk.quarterly_balance_sheet
    except Exception:
        return {}

    def _pick_row(df, names):
        if df is None or df.empty:
            return None
        for n in names:
            if n in df.index:
                return df.loc[n]
        return None

    def _build_side(inc_df, bs_df, max_c):
        if inc_df is None or inc_df.empty:
            return [], {}
        cols_sorted = sorted(list(inc_df.columns))[-max_c:]
        c_meta = [{"key": c.strftime("%Y%m"), "title": c.strftime("%Y.%m"), "is_est": False} for c in cols_sorted]
        rev = _pick_row(inc_df, ["Total Revenue", "Operating Revenue"])
        op = _pick_row(inc_df, ["Operating Income", "EBIT"])
        ni = _pick_row(inc_df, ["Net Income", "Net Income Common Stockholders"])
        eps = _pick_row(inc_df, ["Diluted EPS", "Basic EPS"])
        eq = _pick_row(bs_df, ["Stockholders Equity", "Common Stock Equity", "Total Equity Gross Minority Interest"])
        liab = _pick_row(bs_df, ["Total Liabilities Net Minority Interest", "Total Debt"])

        rows_out = {
            "매출액(백만$)": {}, "영업이익(백만$)": {}, "당기순이익(백만$)": {},
            "영업이익률(%)": {}, "순이익률(%)": {}, "ROE(%)": {}, "부채비율(%)": {}, "EPS($)": {},
        }
        for c, meta in zip(cols_sorted, c_meta):
            k = meta["key"]
            rv = float(rev[c]) if (rev is not None and c in rev.index and pd.notna(rev[c])) else np.nan
            ov = float(op[c]) if (op is not None and c in op.index and pd.notna(op[c])) else np.nan
            nv = float(ni[c]) if (ni is not None and c in ni.index and pd.notna(ni[c])) else np.nan
            ev = float(eps[c]) if (eps is not None and c in eps.index and pd.notna(eps[c])) else np.nan
            eqv = float(eq[c]) if (eq is not None and c in eq.index and pd.notna(eq[c])) else np.nan
            lbv = float(liab[c]) if (liab is not None and c in liab.index and pd.notna(liab[c])) else np.nan

            rows_out["매출액(백만$)"][k] = f"{rv / 1e6:,.0f}" if pd.notna(rv) else ""
            rows_out["영업이익(백만$)"][k] = f"{ov / 1e6:,.0f}" if pd.notna(ov) else ""
            rows_out["당기순이익(백만$)"][k] = f"{nv / 1e6:,.0f}" if pd.notna(nv) else ""
            rows_out["영업이익률(%)"][k] = f"{(ov / rv * 100):.2f}" if (pd.notna(ov) and pd.notna(rv) and rv != 0) else ""
            rows_out["순이익률(%)"][k] = f"{(nv / rv * 100):.2f}" if (pd.notna(nv) and pd.notna(rv) and rv != 0) else ""
            rows_out["ROE(%)"][k] = f"{(nv / eqv * 100):.2f}" if (pd.notna(nv) and pd.notna(eqv) and eqv > 0) else ""
            rows_out["부채비율(%)"][k] = f"{(lbv / eqv * 100):.2f}" if (pd.notna(lbv) and pd.notna(eqv) and eqv > 0) else ""
            rows_out["EPS($)"][k] = f"{ev:,.2f}" if pd.notna(ev) else ""
        return c_meta, rows_out

    ann_cols, ann_rows = _build_side(ann_inc, ann_bs, 4)
    qtr_cols, qtr_rows = _build_side(qtr_inc, qtr_bs, 5)
    if not ann_cols and not qtr_cols:
        return {}
    return {
        "annual_cols": ann_cols,
        "quarter_cols": qtr_cols,
        "annual_rows": ann_rows,
        "quarter_rows": qtr_rows,
        "ifrs_label": "US GAAP",
        "source": "Yahoo Finance 재무제표",
        "unit_note": "단위: 백만 달러($M), $, %",
        "custom_row_order": [
            "매출액(백만$)", "영업이익(백만$)", "당기순이익(백만$)",
            "영업이익률(%)", "순이익률(%)", "ROE(%)", "부채비율(%)", "EPS($)",
        ],
    }


def build_classic_naver_financials_html(fin_data: dict, target_code: str = "", show_header: bool = True) -> str:
    """예전 네이버금융 스타일 '기업실적분석' HTML 테이블 생성 (모바일 스크롤 겹침 없음 + 보고서 공용)"""
    if not fin_data:
        return ""
    ann_cols = fin_data.get("annual_cols", [])
    qtr_cols = fin_data.get("quarter_cols", [])
    if not ann_cols and not qtr_cols:
        return ""

    ann_rows = fin_data.get("annual_rows", {})
    qtr_rows = fin_data.get("quarter_rows", {})
    ifrs_label = fin_data.get("ifrs_label", "IFRS 연결")
    ifrs_html = "<br>".join(ifrs_label.split()) if " " in ifrs_label else ifrs_label
    row_order = fin_data.get("custom_row_order") or [r[0] for r in CLASSIC_FIN_ROWS]
    sep_set = CLASSIC_SEP_LABELS | {"EPS($)", "주당배당금($)"}

    # 그룹 헤더 (좌측 고정 코너 + 최근 연간 실적 | 최근 분기 실적)
    grp_cells = ['<th rowspan="3" class="sticky-corner">주요재무정보</th>']
    if ann_cols:
        grp_cells.append(f'<th colspan="{len(ann_cols)}">최근 연간 실적</th>')
    if qtr_cols:
        cls_sp = ' class="split-left"' if ann_cols else ""
        grp_cells.append(f'<th colspan="{len(qtr_cols)}"{cls_sp}>최근 분기 실적</th>')

    period_cells = []
    ifrs_cells = []
    for c in ann_cols:
        cls_attr = ' class="est-col"' if c["is_est"] else ""
        title_html = f'{c["title"]} <span class="est-tag">(E)</span>' if c["is_est"] else c["title"]
        period_cells.append(f"<th{cls_attr}>{title_html}</th>")
        ifrs_cells.append(f"<th{cls_attr}>{ifrs_html}</th>")

    for idx, c in enumerate(qtr_cols):
        cls_list = []
        if idx == 0 and ann_cols:
            cls_list.append("split-left")
        if c["is_est"]:
            cls_list.append("est-col")
        cls_attr = f' class="{" ".join(cls_list)}"' if cls_list else ""
        title_html = f'{c["title"]} <span class="est-tag">(E)</span>' if c["is_est"] else c["title"]
        period_cells.append(f"<th{cls_attr}>{title_html}</th>")
        ifrs_cells.append(f"<th{cls_attr}>{ifrs_html}</th>")

    body_rows = []
    for r_name in row_order:
        a_map = ann_rows.get(r_name, {})
        q_map = qtr_rows.get(r_name, {})
        tr_cls = ' class="sep-row"' if r_name in sep_set else ""
        tds = [f'<th class="metric-name">{r_name}</th>']

        for c in ann_cols:
            v = a_map.get(c["key"], "")
            cls_list = []
            if c["is_est"]:
                cls_list.append("est-col")
            if v.startswith("-"):
                cls_list.append("neg-val")
            cls_attr = f' class="{" ".join(cls_list)}"' if cls_list else ""
            tds.append(f"<td{cls_attr}>{v}</td>")

        for idx, c in enumerate(qtr_cols):
            v = q_map.get(c["key"], "")
            cls_list = []
            if idx == 0 and ann_cols:
                cls_list.append("split-left")
            if c["is_est"]:
                cls_list.append("est-col")
            if v.startswith("-"):
                cls_list.append("neg-val")
            cls_attr = f' class="{" ".join(cls_list)}"' if cls_list else ""
            tds.append(f"<td{cls_attr}>{v}</td>")

        body_rows.append(f"<tr{tr_cls}>{''.join(tds)}</tr>")

    more_link = ""
    if re.match(r"^\d{6}$", str(target_code)):
        more_link = (
            f'<a href="https://finance.naver.com/item/main.naver?code={target_code}" '
            f'target="_blank" style="font-size:0.82rem;color:#475569;text-decoration:none;font-weight:700;">'
            f'네이버금융 원문 보기 ▸</a>'
        )
    elif fin_data.get("reuters_code"):
        more_link = (
            f'<a href="https://m.stock.naver.com/worldstock/stock/{fin_data["reuters_code"]}/finance/annual" '
            f'target="_blank" style="font-size:0.82rem;color:#475569;text-decoration:none;font-weight:700;">'
            f'네이버 해외주식 원문 ▸</a>'
        )

    head_html = ""
    if show_header:
        head_html = (
            f'<div class="naver-fin-head">'
            f'<div><span class="naver-fin-title">📊 기업실적분석 (구 네이버금융 버전)</span> '
            f'<span class="naver-fin-sub">&nbsp;· {fin_data.get("unit_note", "")} · 출처: {fin_data.get("source", "")}</span></div>'
            f'<div>{more_link}</div>'
            f'</div>'
        )

    raw_html = f"""
<div class="naver-fin-wrap">
{head_html}
<div class="naver-fin-scroll">
<table class="naver-classic-tbl">
<thead>
<tr class="grp-row">{''.join(grp_cells)}</tr>
<tr class="period-row">{''.join(period_cells)}</tr>
<tr class="ifrs-row">{''.join(ifrs_cells)}</tr>
</thead>
<tbody>
{''.join(body_rows)}
</tbody>
</table>
</div>
</div>
"""
    return _clean_html(raw_html)


def render_realtime_valuation_panel(
    code: str, stock_name: str, currency: str,
    res_close: float, res_pct: float, panel_key: str,
    df_fallback: pd.DataFrame = None,
):
    """
    실시간 시세 + PER + 시가배당률 + PBR + 시가총액 + 당일 호가/52주 정보를
    별도 전용 카드로 선명하게 표시. (Returns (rt_dict, val_dict))
    """
    is_kr_code = bool(re.match(r"^\d{6}$", str(code)))

    top_l, top_r = st.columns([3.8, 1.1])
    with top_l:
        st.markdown(f"#### ⚡ {stock_name} ({code}) 실시간 시세 · PER · 시가배당률")
    with top_r:
        if st.button("🔄 실시간 갱신", key=f"rt_refresh_{panel_key}_{code}", width="stretch"):
            fetch_kr_realtime_quote.clear()
            fetch_kr_valuation_info.clear()
            fetch_us_realtime_and_valuation.clear()
            st.rerun()

    if is_kr_code:
        rt = fetch_kr_realtime_quote(code)
        val = fetch_kr_valuation_info(code)
    else:
        rt, val = fetch_us_realtime_and_valuation(code)

    # 일봉 DataFrame 폴백 수치 (실시간 API 지연 시에도 전일/시가/고가/저가/거래량/52주 절대 '-' 방지)
    fb_last = fb_open = fb_high = fb_low = fb_vol = fb_trdval = fb_h52 = fb_l52 = "-"
    fb_date = ""
    if df_fallback is not None and len(df_fallback) >= 2:
        last_r = df_fallback.iloc[-1]
        prev_r = df_fallback.iloc[-2]
        fb_date = df_fallback.index[-1].strftime("%Y-%m-%d")
        pfx = "$" if currency == "$" else ""
        sfx = "원" if currency == "원" else ""
        fb_last = f"{pfx}{fmt_price(float(prev_r['Close']), currency)}{sfx}"
        fb_open = f"{pfx}{fmt_price(float(last_r['Open']), currency)}{sfx}"
        fb_high = f"{pfx}{fmt_price(float(last_r['High']), currency)}{sfx}"
        fb_low = f"{pfx}{fmt_price(float(last_r['Low']), currency)}{sfx}"
        v_num = float(last_r["Volume"])
        if v_num > 0:
            fb_vol = f"{fmt_kr_vol(v_num, False)}주 ({int(v_num):,}주)"
            tv_raw = float(last_r["Close"]) * v_num
            if currency == "원":
                fb_trdval = f"{tv_raw / 1e8:,.0f}억원"
            else:
                fb_trdval = f"${tv_raw / 1e9:.2f}B" if tv_raw >= 1e9 else f"${tv_raw / 1e6:,.1f}M"
        sub_252 = df_fallback.iloc[-252:]
        fb_h52 = f"{pfx}{fmt_price(float(sub_252['High'].max()), currency)}{sfx}"
        fb_l52 = f"{pfx}{fmt_price(float(sub_252['Low'].min()), currency)}{sfx}"

    # 실시간가 우선, 실패 시 일봉 종가 폴백
    disp_price = rt["price"] if rt.get("ok") else res_close
    disp_fluc = rt["fluc_rt"] if rt.get("ok") else res_pct
    disp_chg = rt.get("change", 0.0) if rt.get("ok") else 0.0

    if disp_fluc > 0:
        chg_cls, tri = "rt-chg-up", "▲"
    elif disp_fluc < 0:
        chg_cls, tri = "rt-chg-dn", "▼"
    else:
        chg_cls, tri = "rt-chg-flat", "-"

    mkt_st = rt.get("market_status", "")
    if mkt_st == "OPEN":
        st_badge = '<span class="rt-badge-live">🟢 장중 실시간</span>'
    elif rt.get("ok"):
        st_badge = '<span class="rt-badge-close">⚪ 장마감 (최신 체결)</span>'
    else:
        st_badge = '<span class="rt-badge-close">⚪ 일봉 종가 기준</span>'

    def _fmt_cur_val(num_val: float) -> str:
        return f"${fmt_price(num_val, currency)}" if currency == "$" else f"{fmt_price(num_val, currency)}원"

    over_badge = ""
    if rt.get("over_price"):
        ov_st = "시간외" if not rt.get("over_status") else f"시간외({rt['over_status']})"
        ov_f = f" ({rt['over_fluc']}%)" if rt.get("over_fluc") else ""
        ov_p = f"${rt['over_price']}" if currency == "$" and not str(rt["over_price"]).startswith("$") else f"{rt['over_price']}{currency if currency == '원' else ''}"
        over_badge = f'<span class="rt-badge-over">🌙 {ov_st} {ov_p}{ov_f}</span>'

    chg_str = (
        f"{tri} {_fmt_cur_val(abs(disp_chg))} ({disp_fluc:+.2f}%)"
        if rt.get("ok")
        else f"{tri} {disp_fluc:+.2f}%"
    )
    time_txt = f"기준시각: {rt.get('traded_at')}" if rt.get("traded_at") else f"일봉 기준일: {fb_date or '-'}"

    # 당일 실시간 거래 스트립 값 조합 (실시간 -> 투자지표 -> 일봉 폴백)
    s_last = val.get("last_close") if val.get("last_close") not in (None, "", "-") else fb_last
    s_open = _fmt_cur_val(rt["open"]) if (rt.get("ok") and rt.get("open", 0) > 0) else (val.get("open") if val.get("open") not in (None, "", "-") else fb_open)
    s_high = _fmt_cur_val(rt["high"]) if (rt.get("ok") and rt.get("high", 0) > 0) else (val.get("high") if val.get("high") not in (None, "", "-") else fb_high)
    s_low = _fmt_cur_val(rt["low"]) if (rt.get("ok") and rt.get("low", 0) > 0) else (val.get("low") if val.get("low") not in (None, "", "-") else fb_low)
    s_vol = (
        f"{fmt_kr_vol(rt['volume'], False)}주 ({int(rt['volume']):,}주)"
        if (rt.get("ok") and rt.get("volume", 0) > 0)
        else (val.get("volume") if val.get("volume") not in (None, "", "-") else fb_vol)
    )
    s_trdval = rt.get("trdval_str") or (val.get("trdval") if val.get("trdval") not in (None, "", "-") else fb_trdval)
    h52_show = val.get("high_52w") if val.get("high_52w") not in (None, "", "-") else fb_h52
    l52_show = val.get("low_52w") if val.get("low_52w") not in (None, "", "-") else fb_l52
    s_52w = f"{h52_show} / {l52_show}"

    cons_txt = ""
    if val.get("target_price") not in (None, "", "-"):
        op_s = f" · 의견 {val['opinion']}" if val.get("opinion") not in (None, "", "-") else ""
        cons_txt = f'<span>목표주가: <b>{val["target_price"]}</b>{op_s}</span>'

    per_sub = f"추정 PER {val.get('cns_per', '-')} · EPS {val.get('eps', '-')}"
    div_sub = f"주당배당금 {val.get('dividend', '-')}"
    pbr_sub = f"BPS {val.get('bps', '-')}"
    mcap_sub = f"외국인소진율 {val.get('foreign_rate', '-')}" if is_kr_code else f"52주 최고 {h52_show}"

    panel_html = _clean_html(f"""
<div class="rt-panel">
<div class="rt-header">
<div class="rt-title-wrap">
{st_badge}
<span class="rt-price">{_fmt_cur_val(disp_price)}</span>
<span class="{chg_cls}">{chg_str}</span>
{over_badge}
</div>
<div class="rt-time">{time_txt} · {rt.get('source') or val.get('source') or '일봉 시세'}</div>
</div>
<div class="val-grid">
<div class="val-card highlight-per">
<div class="val-lbl">PER (주가수익비율)</div>
<div class="val-num">{val.get('per', '-')}</div>
<div class="val-sub">{per_sub}</div>
</div>
<div class="val-card highlight-div">
<div class="val-lbl">시가배당률 (배당수익률)</div>
<div class="val-num">{val.get('div_yield', '-')}</div>
<div class="val-sub">{div_sub}</div>
</div>
<div class="val-card">
<div class="val-lbl">PBR (주가순자산비율)</div>
<div class="val-num">{val.get('pbr', '-')}</div>
<div class="val-sub">{pbr_sub}</div>
</div>
<div class="val-card">
<div class="val-lbl">시가총액</div>
<div class="val-num">{val.get('market_value', '-')}</div>
<div class="val-sub">{mcap_sub}</div>
</div>
</div>
<div class="rt-strip">
<span>전일: <b>{s_last}</b></span>
<span>시가: <b>{s_open}</b></span>
<span>고가: <b style="color:#E12343">{s_high}</b></span>
<span>저가: <b style="color:#1763B6">{s_low}</b></span>
<span>거래량: <b>{s_vol}</b></span>
<span>거래대금: <b>{s_trdval}</b></span>
<span>52주 최고/최저: <b>{s_52w}</b></span>
{cons_txt}
</div>
</div>
""")
    st.markdown(panel_html, unsafe_allow_html=True)
    return rt, val


# =========================================================
# 4. 날짜별 · 기간별 강세 업종 분석 엔진 (신규)
# =========================================================
@st.cache_data(ttl=1200)
def analyze_strong_sectors(is_kr: bool, mkt_ret_20: float, mkt_ret_60: float):
    """
    업종 대표 ETF 일봉 데이터를 병렬 수집해:
    1) 기간별(1일 · 5일 · 1개월 · 3개월 · 3개월 지수대비 RS) 강세 업종 순위표
    2) 날짜별(최근 10거래일) 업종 등락률 매트릭스 & 날짜별 TOP 3 강세 업종 요약표
    3) 최근 60거래일 누적 수익률 비교 차트용 데이터
    """
    sector_list = KR_SECTOR_ETFS if is_kr else US_SECTOR_ETFS

    def _load_one(item):
        sec_name, code, etf_name = item
        df, src = get_price_data(code)
        if len(df) < 25:
            return None
        return (sec_name, code, etf_name, df, src)

    loaded = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = [ex.submit(_load_one, it) for it in sector_list]
        for f in as_completed(futs):
            res = f.result()
            if res is not None:
                loaded.append(res)

    if not loaded:
        return None

    summary_rows = []
    daily_pct_dict = {}
    cum60_dict = {}

    for sec_name, code, etf_name, df, src in loaded:
        close_now = float(df["Close"].iloc[-1])
        r1 = float(df["PctChange"].iloc[-1] * 100) if pd.notna(df["PctChange"].iloc[-1]) else 0.0
        r5 = (close_now / float(df["Close"].iloc[-6]) - 1) * 100 if len(df) >= 6 else 0.0
        r20 = (close_now / float(df["Close"].iloc[-21]) - 1) * 100 if len(df) >= 21 else 0.0
        r60 = (close_now / float(df["Close"].iloc[-61]) - 1) * 100 if len(df) >= 61 else r20
        rs60 = r60 - mkt_ret_60
        above_50 = bool(close_now > float(df["MA50"].iloc[-1])) if pd.notna(df["MA50"].iloc[-1]) else False

        if above_50 and r20 > 0 and rs60 > 0:
            grade = "🔥 주도 강세"
        elif above_50 and (r20 > 0 or r60 > 0):
            grade = "📈 강세 유지"
        elif r5 > 2.0:
            grade = "⚡ 단기 반등"
        else:
            grade = "⏸️ 약세/조정"

        summary_rows.append({
            "상태": grade,
            "업종": sec_name,
            "대표 ETF": f"{etf_name} ({code})",
            "당일(%)": round(r1, 2),
            "1주(%)": round(r5, 2),
            "1개월(%)": round(r20, 2),
            "3개월(%)": round(r60, 2),
            "3개월 RS(%p)": round(rs60, 1),
            "50일선": "위 ✅" if above_50 else "아래 ❌",
        })

        s_pct = (df["PctChange"].iloc[-10:] * 100).round(2)
        daily_pct_dict[sec_name] = s_pct

        sub60 = df["Close"].iloc[-60:]
        if len(sub60) >= 20:
            cum60_dict[sec_name] = ((sub60 / sub60.iloc[0]) - 1.0) * 100.0

    summary_df = pd.DataFrame(summary_rows).sort_values(by=["3개월(%)", "1개월(%)"], ascending=False).reset_index(drop=True)

    # 날짜별 매트릭스 (행: 날짜 최신순, 열: 업종)
    daily_df = pd.DataFrame(daily_pct_dict).sort_index(ascending=False)
    daily_df.index = [d.strftime("%Y-%m-%d") for d in daily_df.index]

    # 날짜별 강세 업종 TOP 3 요약표
    by_date_rows = []
    for dt_str, row in daily_df.iterrows():
        valid_row = row.dropna().sort_values(ascending=False)
        if valid_row.empty:
            continue
        top3 = valid_row.head(3)
        bot1 = valid_row.tail(1)
        by_date_rows.append({
            "날짜": dt_str,
            "🥇 1위 강세 업종": f"{top3.index[0]} ({top3.iloc[0]:+.2f}%)" if len(top3) >= 1 else "-",
            "🥈 2위 강세 업종": f"{top3.index[1]} ({top3.iloc[1]:+.2f}%)" if len(top3) >= 2 else "-",
            "🥉 3위 강세 업종": f"{top3.index[2]} ({top3.iloc[2]:+.2f}%)" if len(top3) >= 3 else "-",
            "📉 당일 최약세": f"{bot1.index[0]} ({bot1.iloc[0]:+.2f}%)" if len(bot1) >= 1 else "-",
        })
    by_date_df = pd.DataFrame(by_date_rows)

    cum60_df = pd.DataFrame(cum60_dict).sort_index()
    return {
        "summary_df": summary_df,
        "daily_matrix_df": daily_df,
        "by_date_df": by_date_df,
        "cum60_df": cum60_df,
    }


def draw_sector_trend_chart(cum60_df: pd.DataFrame, top_sectors: list):
    fig = go.Figure()
    palette = ["#E12343", "#F59E0B", "#03C75A", "#2563EB", "#8B5CF6", "#0D9488"]
    for i, sec in enumerate(top_sectors[:6]):
        if sec not in cum60_df.columns:
            continue
        s = cum60_df[sec].dropna()
        fig.add_trace(go.Scatter(
            x=s.index, y=s.values, name=sec, mode="lines",
            line=dict(width=2.3, color=palette[i % len(palette)]),
            hovertemplate=f"<b>{sec}</b>: %{{y:+.2f}}%<extra></extra>",
        ))
    fig.add_hline(y=0, line_dash="dot", line_color="#94A3B8", line_width=1)
    fig.update_layout(
        height=390,
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(family="Malgun Gothic, Apple SD Gothic Neo, Noto Sans KR, sans-serif", size=12, color="#334155"),
        margin=dict(l=12, r=16, t=44, b=28),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
        hovermode="x unified",
    )
    fig.update_xaxes(rangebreaks=[dict(bounds=["sat", "mon"])], tickformat="%y.%m.%d", showgrid=True, gridcolor="#EDF2F7")
    fig.update_yaxes(side="right", ticksuffix="%", showgrid=True, gridcolor="#EDF2F7", automargin=True)
    return fig


def draw_sector_heatmap(daily_matrix_df: pd.DataFrame, ordered_sectors: list):
    """날짜별(가로) × 업종별(세로) 강세/약세 등락률 히트맵"""
    cols = [c for c in ordered_sectors if c in daily_matrix_df.columns]
    # 날짜는 왼쪽->오른쪽 시간순(과거->최신)
    mat = daily_matrix_df[cols].iloc[::-1].T
    z_vals = mat.values
    text_vals = [[f"{v:+.1f}%" if pd.notna(v) else "-" for v in row] for row in z_vals]

    fig = go.Figure(data=go.Heatmap(
        z=z_vals,
        x=[d[5:] for d in mat.columns],  # MM-DD
        y=mat.index.tolist(),
        text=text_vals,
        texttemplate="%{text}",
        textfont=dict(size=11),
        colorscale=[[0.0, "#1763B6"], [0.5, "#F8FAFC"], [1.0, "#E12343"]],
        zmid=0, zmin=-4.0, zmax=4.0,
        colorbar=dict(title="등락률(%)", ticksuffix="%", thickness=14),
        hovertemplate="업종: <b>%{y}</b><br>날짜: %{x}<br>등락률: <b>%{text}</b><extra></extra>",
    ))
    fig.update_layout(
        height=max(420, len(cols) * 28 + 90),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(family="Malgun Gothic, Apple SD Gothic Neo, Noto Sans KR, sans-serif", size=12, color="#1E293B"),
        margin=dict(l=10, r=10, t=24, b=28),
        yaxis=dict(autorange="reversed", automargin=True),
        xaxis=dict(side="top"),
    )
    return fig


# =========================================================
# 5. 시장 진단: 건강한 시장 3대 조건 + 대량 매도일(0.2%) + FTD 정합성 교정
# =========================================================
def detect_distribution_days(df: pd.DataFrame, window: int = 25, include_stalling: bool = False):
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


def detect_ftd(df: pd.DataFrame, dist_dates: list, total_dist_days: int, lookback: int = 45):
    sub = df.iloc[-lookback:].copy()
    if len(sub) < 12:
        return {"detected": False, "events": [], "valid_dates": [], "stage": "데이터 부족", "is_warning": False}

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
                        ftd_dt = idx[d]
                        still_above_low = float(sub["Low"].iloc[d:].min()) >= pivot_low
                        post_dist_cnt = sum(1 for dt_d in dist_dates if dt_d > ftd_dt)
                        is_clean_valid = still_above_low and (post_dist_cnt < 4)

                        if not still_above_low:
                            status_txt = "❌ 저점 이탈(무효)"
                        elif post_dist_cnt >= 4:
                            status_txt = f"⚠️ 이후 대량매도 {post_dist_cnt}회(약화)"
                        else:
                            status_txt = "✅ 저점 유지(유효)"

                        vol_chg = ((vols[d] / prev_vols[d]) - 1) * 100 if prev_vols[d] > 0 else 0.0
                        events.append({
                            "dt": ftd_dt,
                            "FTD 날짜": ftd_dt.strftime("%Y-%m-%d"),
                            "저점 날짜": idx[i].strftime("%Y-%m-%d"),
                            "반등 일차": f"{rally_day}거래일째",
                            "상승률": f"+{pcts[d] * 100:.2f}%",
                            "거래량 증감": f"+{vol_chg:.1f}%",
                            "유효 상태": status_txt,
                            "is_valid": is_clean_valid,
                            "post_dist_cnt": post_dist_cnt,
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
    is_warning = False

    if total_dist_days >= 4:
        is_warning = True
        if uniq_events:
            last_dt = uniq_events[0]["FTD 날짜"]
            stage = f"⚠️ 과거 FTD({last_dt}) 이후 대량매도일 {total_dist_days}회 누적 — 복귀 신호 약화(관망)"
        else:
            stage = f"⚠️ 대량매도일 {total_dist_days}회 누적 — 신규 매수 중단 · 새 FTD 출현 대기"
    elif above_50 and above_200:
        stage = "🟢 4단계 정상 추세 (50·200일선 위 — 정상 투자 80–100%)"
    elif valid_events and above_200:
        stage = f"🟢 4단계 복귀 (FTD {valid_events[0]['FTD 날짜']} · 200일선 회복 — 비중 80–100%)"
    elif valid_events and above_50:
        stage = f"🟡 3단계 복귀 (FTD {valid_events[0]['FTD 날짜']} · 50일선 돌파 — 비중 40–50%)"
    elif valid_events:
        stage = f"🔵 2단계 FTD 출현 ({valid_events[0]['FTD 날짜']} — 선도주 1–2개 시험 매수 10–20%)"
    else:
        stage = "⚪ 1단계 / 관망 (유효 FTD 미출현 — 현금 보유 대기)"

    return {
        "detected": len(valid_events) > 0,
        "events": uniq_events,
        "valid_dates": [e["dt"] for e in valid_events],
        "stage": stage,
        "is_warning": is_warning,
    }


def analyze_market(index_ticker: str, dist_window: int = 25, include_stalling: bool = False):
    df, source_name = get_price_data(index_ticker)
    if len(df) < 205:
        return None

    latest = df.iloc[-1]
    prev_5 = df.iloc[-6]
    prev_10 = df.iloc[-11]

    above_ma50 = bool(latest["Close"] > latest["MA50"])
    slope_ma50 = bool(latest["MA50"] > prev_5["MA50"])
    slope_ma200 = bool(latest["MA200"] > prev_10["MA200"])

    dist_info = detect_distribution_days(df, window=dist_window, include_stalling=include_stalling)
    dist_days = dist_info["total_count"]
    ftd_info = detect_ftd(df, dist_info["dates"], dist_days, lookback=45)

    passed = sum([above_ma50, slope_ma50, slope_ma200])

    if passed == 3 and dist_days <= 2:
        status, badge_cls = "🟢 건강한 시장 (정상 매수 가능)", "badge-green"
        action = "3대 조건 충족 · 대량 매도일 2회 이하 → 정상 매수 진행"
    elif dist_days >= 6 or passed <= 1:
        status, badge_cls = "🔴 위험 / 휴식 구간 (매수 중단)", "badge-red"
        action = "신규 매수 중단 · 보유 물량 축소 후 새 FTD 복귀 대기"
    elif dist_days >= 4:
        status, badge_cls = "🟠 경고 (기관 매도 누적)", "badge-orange"
        action = "신규 매수 중단 · 약한 종목 선별 축소 및 현금 확대"
    elif passed == 2 or dist_days == 3:
        status, badge_cls = "🟡 주의 / 신중 접근 (소액)", "badge-yellow"
        action = "신규 매수 자제(소액 대응) · 보유 종목 약화 여부 점검"
    else:
        status, badge_cls = "🟡 보수적 접근 필요", "badge-yellow"
        action = "방향성 확인 전까지 보수적 대응"

    mkt_ret_20 = (float(latest["Close"]) / float(df["Close"].iloc[-21]) - 1) * 100
    mkt_ret_60 = (float(latest["Close"]) / float(df["Close"].iloc[-61]) - 1) * 100

    return {
        "df": df,
        "source": source_name,
        "is_kr_index": index_ticker in ("KOSPI", "KOSDAQ", "^KS11", "^KQ11") and source_name == "네이버 증권",
        "date": df.index[-1].strftime("%Y-%m-%d"),
        "close": float(latest["Close"]),
        "pct_change": float(latest["PctChange"] * 100),
        "ma50": float(latest["MA50"]),
        "ma200": float(latest["MA200"]),
        "above_ma50": above_ma50,
        "slope_ma50": slope_ma50,
        "slope_ma200": slope_ma200,
        "passed_count": passed,
        "dist_window": dist_window,
        "dist_info": dist_info,
        "dist_days": dist_days,
        "ftd_info": ftd_info,
        "status": status,
        "badge_cls": badge_cls,
        "action": action,
        "mkt_ret_20": mkt_ret_20,
        "mkt_ret_60": mkt_ret_60,
    }


# =========================================================
# 6. 개별 종목 평가 + 추세 약화 / 천장 신호 자동 점검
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
# 7. 네이버 증권 스타일 일봉 차트 (오른쪽 Y축 · 한글 거래량 눈금 · 한글 툴팁)
# =========================================================
def build_kr_hover_texts(sub_df: pd.DataFrame, currency: str, is_kr_index: bool = False):
    candle_hover = []
    vol_hover = []
    for dt, r in sub_df.iterrows():
        d_str = dt.strftime("%Y-%m-%d")
        pct = float(r["PctChange"] * 100) if pd.notna(r["PctChange"]) else 0.0
        if is_kr_index:
            o, h, l, c = f"{r['Open']:,.2f}", f"{r['High']:,.2f}", f"{r['Low']:,.2f}", f"{r['Close']:,.2f}"
        else:
            o = fmt_price(r["Open"], currency)
            h = fmt_price(r["High"], currency)
            l = fmt_price(r["Low"], currency)
            c = fmt_price(r["Close"], currency)
        v_kr = fmt_kr_vol(r["Volume"], is_kr_index=is_kr_index)
        v_raw = int(r["Volume"] * 1000) if is_kr_index else int(r["Volume"])
        candle_hover.append(
            f"<b>{d_str}</b><br>"
            f"시가: {o} | 고가: {h}<br>"
            f"저가: {l} | <b>종가: {c} ({pct:+.2f}%)</b><br>"
            f"거래량: {v_kr}주 ({v_raw:,}주)"
        )
        vol_hover.append(f"<b>{d_str}</b><br>거래량: <b>{v_kr}주</b> ({v_raw:,}주)")
    return candle_hover, vol_hover


def draw_market_chart(mkt: dict, days: int = 120):
    sub_df = mkt["df"].iloc[-days:]
    is_kr_idx = mkt.get("is_kr_index", False)
    candle_hover, vol_hover = build_kr_hover_texts(sub_df, currency="", is_kr_index=is_kr_idx)

    fig = make_subplots(
        rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.05, row_heights=[0.74, 0.26]
    )

    fig.add_trace(go.Candlestick(
        x=sub_df.index, open=sub_df["Open"], high=sub_df["High"],
        low=sub_df["Low"], close=sub_df["Close"], name="지수 일봉",
        increasing_line_color="#E12343", increasing_fillcolor="#E12343",
        decreasing_line_color="#1763B6", decreasing_fillcolor="#1763B6",
        hoverinfo="text", text=candle_hover,
    ), row=1, col=1)

    fig.add_trace(go.Scatter(x=sub_df.index, y=sub_df["MA20"], line=dict(color="#03C75A", width=1.3), name="20일선", hovertemplate="20일선: %{y:,.2f}<extra></extra>"), row=1, col=1)
    fig.add_trace(go.Scatter(x=sub_df.index, y=sub_df["MA50"], line=dict(color="#F59E0B", width=2.0), name="50일선", hovertemplate="50일선: %{y:,.2f}<extra></extra>"), row=1, col=1)
    fig.add_trace(go.Scatter(x=sub_df.index, y=sub_df["MA200"], line=dict(color="#8B5CF6", width=2.0), name="200일선", hovertemplate="200일선: %{y:,.2f}<extra></extra>"), row=1, col=1)

    dist_dates = [d for d in mkt["dist_info"]["dates"] if d in sub_df.index]
    if dist_dates:
        y_span = max(1.0, float(sub_df["High"].max() - sub_df["Low"].min()))
        offset = y_span * 0.035
        fig.add_trace(go.Scatter(
            x=dist_dates, y=sub_df.loc[dist_dates, "High"] + offset,
            mode="markers",
            marker=dict(symbol="triangle-down", size=11, color="#DC2626", line=dict(width=1, color="#FFFFFF")),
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
            x=ftd_dates, y=sub_df.loc[ftd_dates, "Low"] - offset,
            mode="markers+text", text=texts, textposition="bottom center",
            textfont=dict(size=11, color="#047857", family="Malgun Gothic, Noto Sans KR, sans-serif"),
            marker=dict(symbol="triangle-up", size=12, color="#10B981", line=dict(width=1, color="#FFFFFF")),
            name="유효 FTD (▲)",
            hovertemplate="<b>유효 FTD</b><br>날짜: %{x|%Y-%m-%d}<br>종가: %{customdata[0]:,.2f} (%{customdata[1]:+.2f}%)<extra></extra>",
            customdata=np.column_stack([sub_df.loc[ftd_dates, "Close"], sub_df.loc[ftd_dates, "PctChange"] * 100]),
        ), row=1, col=1)

    colors = ["#E12343" if c >= o else "#1763B6" for c, o in zip(sub_df["Close"], sub_df["Open"])]
    fig.add_trace(go.Bar(x=sub_df.index, y=sub_df["Volume"], marker_color=colors, name="거래량", opacity=0.78, hoverinfo="text", text=vol_hover), row=2, col=1)
    fig.add_trace(go.Scatter(x=sub_df.index, y=sub_df["Vol50"], line=dict(color="#475569", width=1.4, dash="dot"), name="50일 평균거래량", hoverinfo="skip"), row=2, col=1)

    vol_tickvals, vol_ticktext = make_kr_vol_ticks(float(sub_df["Volume"].max()), is_kr_index=is_kr_idx)

    fig.update_layout(
        title=None, xaxis_rangeslider_visible=False, height=480,
        plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF",
        font=dict(family="Malgun Gothic, Apple SD Gothic Neo, Noto Sans KR, sans-serif", size=12, color="#334155"),
        margin=dict(l=10, r=14, t=44, b=28),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5, bgcolor="rgba(255,255,255,0.95)", font=dict(size=12)),
        hovermode="x",
    )
    fig.update_xaxes(rangebreaks=[dict(bounds=["sat", "mon"])], tickformat="%y.%m.%d", nticks=8, showgrid=True, gridcolor="#EDF2F7", linecolor="#CBD5E1", mirror=True)
    fig.update_yaxes(side="right", tickformat=",.2f", automargin=True, showgrid=True, gridcolor="#EDF2F7", linecolor="#CBD5E1", mirror=True, row=1, col=1)
    fig.update_yaxes(side="right", tickvals=vol_tickvals, ticktext=vol_ticktext, automargin=True, showgrid=True, gridcolor="#EDF2F7", linecolor="#CBD5E1", mirror=True, row=2, col=1)
    return fig


def draw_stock_chart(
    df: pd.DataFrame, currency: str = "원", days: int = 120,
    buy_price: float = None, stop_price: float = None, target1_price: float = None
):
    sub_df = df.iloc[-days:]
    candle_hover, vol_hover = build_kr_hover_texts(sub_df, currency=currency, is_kr_index=False)

    fig = make_subplots(
        rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.05, row_heights=[0.74, 0.26]
    )
    fig.add_trace(go.Candlestick(
        x=sub_df.index, open=sub_df["Open"], high=sub_df["High"],
        low=sub_df["Low"], close=sub_df["Close"], name="일봉",
        increasing_line_color="#E12343", increasing_fillcolor="#E12343",
        decreasing_line_color="#1763B6", decreasing_fillcolor="#1763B6",
        hoverinfo="text", text=candle_hover,
    ), row=1, col=1)

    price_fmt = ",.0f" if currency == "원" else ",.2f"
    fig.add_trace(go.Scatter(x=sub_df.index, y=sub_df["MA20"], line=dict(color="#03C75A", width=1.4), name="20일선", hovertemplate=f"20일선: %{{y:{price_fmt}}}<extra></extra>"), row=1, col=1)
    fig.add_trace(go.Scatter(x=sub_df.index, y=sub_df["MA50"], line=dict(color="#F59E0B", width=2.0), name="50일선", hovertemplate=f"50일선: %{{y:{price_fmt}}}<extra></extra>"), row=1, col=1)
    fig.add_trace(go.Scatter(x=sub_df.index, y=sub_df["MA200"], line=dict(color="#8B5CF6", width=2.0), name="200일선", hovertemplate=f"200일선: %{{y:{price_fmt}}}<extra></extra>"), row=1, col=1)

    if target1_price and target1_price > 0:
        fig.add_hline(y=target1_price, line_dash="dashdot", line_color="#059669", line_width=1.4, annotation_text=f" 1차 매도 +20% ({fmt_price(target1_price, currency)}) ", annotation_position="top left", annotation_bgcolor="rgba(236,253,245,0.92)", annotation_font_color="#065F46", row=1, col=1)
    if buy_price and buy_price > 0:
        fig.add_hline(y=buy_price, line_dash="dash", line_color="#E12343", line_width=1.5, annotation_text=f" 매수 기준가 ({fmt_price(buy_price, currency)}) ", annotation_position="top right", annotation_bgcolor="rgba(254,242,242,0.92)", annotation_font_color="#991B1B", row=1, col=1)
    if stop_price and stop_price > 0:
        fig.add_hline(y=stop_price, line_dash="dot", line_color="#475569", line_width=1.5, annotation_text=f" 손절선 ({fmt_price(stop_price, currency)}) ", annotation_position="bottom right", annotation_bgcolor="rgba(241,245,249,0.92)", annotation_font_color="#334155", row=1, col=1)

    colors = ["#E12343" if c >= o else "#1763B6" for c, o in zip(sub_df["Close"], sub_df["Open"])]
    fig.add_trace(go.Bar(x=sub_df.index, y=sub_df["Volume"], marker_color=colors, name="거래량", opacity=0.78, hoverinfo="text", text=vol_hover), row=2, col=1)
    fig.add_trace(go.Scatter(x=sub_df.index, y=sub_df["Vol50"], line=dict(color="#475569", width=1.4, dash="dot"), name="50일 평균거래량", hoverinfo="skip"), row=2, col=1)

    vol_tickvals, vol_ticktext = make_kr_vol_ticks(float(sub_df["Volume"].max()), is_kr_index=False)

    fig.update_layout(
        title=None, xaxis_rangeslider_visible=False, height=530,
        plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF",
        font=dict(family="Malgun Gothic, Apple SD Gothic Neo, Noto Sans KR, sans-serif", size=12, color="#334155"),
        margin=dict(l=10, r=14, t=44, b=28),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5, bgcolor="rgba(255,255,255,0.95)", font=dict(size=12)),
        hovermode="x",
    )
    fig.update_xaxes(rangebreaks=[dict(bounds=["sat", "mon"])], tickformat="%y.%m.%d", nticks=8, showgrid=True, gridcolor="#EDF2F7", linecolor="#CBD5E1", mirror=True)
    fig.update_yaxes(side="right", tickformat=price_fmt, automargin=True, showgrid=True, gridcolor="#EDF2F7", linecolor="#CBD5E1", mirror=True, row=1, col=1)
    fig.update_yaxes(side="right", tickvals=vol_tickvals, ticktext=vol_ticktext, automargin=True, showgrid=True, gridcolor="#EDF2F7", linecolor="#CBD5E1", mirror=True, row=2, col=1)
    return fig


def build_recent_verify_table(df: pd.DataFrame, currency: str, is_kr_index: bool = False) -> pd.DataFrame:
    recent = df.iloc[-5:].iloc[::-1]
    rows = []
    for dt, r in recent.iterrows():
        pct = float(r["PctChange"] * 100) if pd.notna(r["PctChange"]) else 0.0
        v_raw = int(r["Volume"] * 1000) if is_kr_index else int(r["Volume"])
        if is_kr_index:
            rows.append({
                "날짜": dt.strftime("%Y-%m-%d"),
                "종가": f"{r['Close']:,.2f}",
                "등락률": f"{pct:+.2f}%",
                "시가": f"{r['Open']:,.2f}",
                "고가": f"{r['High']:,.2f}",
                "저가": f"{r['Low']:,.2f}",
                "거래량(주)": f"{fmt_kr_vol(r['Volume'], True)} ({v_raw:,})",
                "50일선": f"{r['MA50']:,.2f}" if pd.notna(r["MA50"]) else "-",
                "200일선": f"{r['MA200']:,.2f}" if pd.notna(r["MA200"]) else "-",
            })
        else:
            rows.append({
                "날짜": dt.strftime("%Y-%m-%d"),
                "종가": fmt_price(r["Close"], currency),
                "등락률": f"{pct:+.2f}%",
                "시가": fmt_price(r["Open"], currency),
                "고가": fmt_price(r["High"], currency),
                "저가": fmt_price(r["Low"], currency),
                "거래량(주)": f"{fmt_kr_vol(r['Volume'], False)} ({v_raw:,})",
                "20일선": fmt_price(r["MA20"], currency),
                "50일선": fmt_price(r["MA50"], currency),
            })
    return pd.DataFrame(rows)


# =========================================================
# 8. 종목 분석 보고서 생성 (HTML / Markdown)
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
    checklist_rows: list, sizing: dict, fig: go.Figure, user_memo: str,
    val_info: dict = None, fin_data: dict = None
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
        f"- **최근 {mkt['dist_window']}일 대량 매도일:** 총 {mkt['dist_days']}회 (기본 -0.2%↓: {mkt['dist_info']['drop_count']}회, 정체일: {mkt['dist_info']['stall_count']}회)",
        f"- **FTD 복귀 단계:** {mkt['ftd_info']['stage']}",
        "",
        "## 2. 종목 핵심 지표 (실제 종가 기준)",
        f"- **당일 종가:** {p_close} {currency} ({res['pct_change']:+.2f}%)",
        f"- **이동평균선:** 20일선 {p_ma20} | 50일선 {p_ma50} | 200일선 {p_ma200}",
        f"- **상대강도(RS, 60일 지수 대비):** {res['rs_diff']:+.1f}%p (종목 60일 수익률 {res['stock_ret_60']:+.1f}%)",
        f"- **거래량 비율 (50일 평균 대비):** {res['vol_ratio']*100:.0f}% (최근 10일 거래량 마름: {'예' if res['vol_dry_up'] else '아니오'})",
        f"- **베이스 상태:** 12주 고점 대비 -{res['drawdown']:.1f}% | 최대 베이스 깊이 {res['max_base_depth']:.1f}%",
        f"- **패턴 보조 판별:** {res['pattern_hint']}",
        f"- **밸류에이션 (실시간/최신):** PER {(val_info or {}).get('per', '-')} (추정 {(val_info or {}).get('cns_per', '-')}) | PBR {(val_info or {}).get('pbr', '-')} | 시가배당률 {(val_info or {}).get('div_yield', '-')} (주당배당금 {(val_info or {}).get('dividend', '-')}) | 시가총액 {(val_info or {}).get('market_value', '-')}",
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
    v_safe = val_info or {}
    val_summary_html = (
        f"<b>PER:</b> {v_safe.get('per', '-')} (추정 {v_safe.get('cns_per', '-')}) &nbsp;|&nbsp; "
        f"<b>시가배당률:</b> {v_safe.get('div_yield', '-')} (주당배당금 {v_safe.get('dividend', '-')}) &nbsp;|&nbsp; "
        f"<b>PBR:</b> {v_safe.get('pbr', '-')} &nbsp;|&nbsp; "
        f"<b>시가총액:</b> {v_safe.get('market_value', '-')}"
    )
    fin_tbl_html = build_classic_naver_financials_html(fin_data, target_code=ticker, show_header=False) if fin_data else "<div class='box'>재무제표 데이터를 불러오지 못했습니다.</div>"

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
  table.naver-classic-tbl {{ width:100%; border-collapse:collapse; font-size:11.5px; margin:8px 0 14px 0; }}
  table.naver-classic-tbl th, table.naver-classic-tbl td {{ border:1px solid #d5dce4; padding:5px 6px; }}
  table.naver-classic-tbl thead tr.grp-row th {{ background:#f7f9fb; text-align:center; border-top:2px solid #8892a0; }}
  table.naver-classic-tbl thead tr.period-row th {{ background:#fbfcfd; text-align:center; }}
  table.naver-classic-tbl thead tr.ifrs-row th {{ background:#fff; color:#d9531e; text-align:center; font-size:10.5px; }}
  table.naver-classic-tbl th.est-col, table.naver-classic-tbl td.est-col {{ background:#f4faf5; }}
  table.naver-classic-tbl th.split-left, table.naver-classic-tbl td.split-left {{ border-left:2px solid #94a3b8; }}
  table.naver-classic-tbl tbody th.metric-name {{ background:#fbfbfd; text-align:left; font-weight:700; }}
  table.naver-classic-tbl tbody td {{ text-align:right; }}
  table.naver-classic-tbl td.neg-val {{ color:#1763b6; }}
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
    <b>최근 {mkt['dist_window']}거래일 대량 매도일:</b> 총 {mkt['dist_days']}회 (기본 -0.2%↓: {mkt['dist_info']['drop_count']}회 / 정체일: {mkt['dist_info']['stall_count']}회)<br>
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
  <h2>5. 핵심 밸류에이션 &amp; 기업실적분석 (구 네이버금융 버전)</h2>
  <div class="box">{val_summary_html}</div>
  <div>{fin_tbl_html}</div>
  <h2>6. 자동 감지된 경고 신호 및 투자자 메모</h2>
  <div class="box">
    <b>추세 약화 신호 (5대 기준):</b><ul>{weakness_html}</ul>
    <b>천장 신호 (7대 기준):</b><ul>{climax_html}</ul>
    <b>투자자 메모:</b> {user_memo if user_memo.strip() else '(없음)'}
  </div>
</body>
</html>"""

    return html_report, md_report


# =========================================================
# 9. 사이드바: 계좌 · 시장 · 대량매도일 기준 설정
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

st.sidebar.divider()
st.sidebar.markdown("**📉 대량 매도일 판정 설정**")
dist_window = st.sidebar.radio("대량 매도일 관찰 기간", [25, 20], index=0, horizontal=True, help="책 원문 기준은 최근 25거래일입니다.")
include_stalling = st.sidebar.checkbox(
    "정체일(보합·0.1%미만+거래량↑) 포함",
    value=False,
    help="기본 OFF = -0.2% 이상 하락+거래량 증가만 카운트. 책 26장 원문처럼 숨은 분산(정체일)까지 엄격하게 세려면 체크하세요."
)
if st.sidebar.button("🔄 최신 시세 새로고침", width="stretch"):
    st.cache_data.clear()
    st.rerun()

# =========================================================
# 10. 상단 배너
# =========================================================
st.markdown(
    """
    <div class="hero-banner">
      <h1>📈 추세추종 실전 매매 시스템 Pro (v10 · 국내·미국 실시간·모바일 최적화)</h1>
      <p>시장 환경 진단 → 날짜별 강세 업종 → 자동 후보 추천 → 종목 검증 · 보고서 → 보유 종목 매도 점검</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# =========================================================
# [섹션 1] 오늘의 시장 환경 진단
# =========================================================
render_section_header(1, "오늘의 시장 환경 진단", f"실제 종가 · 건강한 시장 3대 조건 · 대량 매도일({dist_window}일) · FTD 복귀 단계")

market_data_dict = {}
card_cols = st.columns(len(index_map))

for idx, (label, idx_ticker) in enumerate(index_map.items()):
    mkt = analyze_market(idx_ticker, dist_window=dist_window, include_stalling=include_stalling)
    market_data_dict[label] = mkt
    with card_cols[idx]:
        if mkt is None:
            st.error(f"{label} 지수 데이터를 불러오지 못했습니다.")
            continue

        pct_color = "#E12343" if mkt["pct_change"] >= 0 else "#1763B6"
        pos_txt = "50일선 위 ✅" if mkt["above_ma50"] else "50일선 아래 ❌"
        ma50_dir = "상승 ↗" if mkt["slope_ma50"] else "하락 ↘"
        ma200_dir = "상승 ↗" if mkt["slope_ma200"] else "하락 ↘"
        ftd_box_cls = "mkt-ftd-warn" if mkt["ftd_info"]["is_warning"] else "mkt-ftd"
        dist_sub = (
            f"-0.2%↓ {mkt['dist_info']['drop_count']}회 · 정체 {mkt['dist_info']['stall_count']}회 포함"
            if include_stalling
            else f"-0.2%↓ 기준 (참고: 정체일 {mkt['dist_info']['stall_count']}회 별도)"
        )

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
                  <div class="mkt-stat-lbl">최근 {dist_window}일 대량매도일</div>
                  <div class="mkt-stat-val">{mkt['dist_days']}회</div>
                  <div class="mkt-stat-sub">{dist_sub}</div>
                </div>
              </div>
              <div class="{ftd_box_cls}">바닥 복귀(FTD) 상태: {mkt['ftd_info']['stage']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

with st.expander("📊 지수 일봉 차트 · 네이버 증권 수치 1:1 대조 · 대량매도일 / FTD 상세 내역", expanded=False):
    m_period_label = st.radio("차트 기간 선택", ["3개월 (60일)", "6개월 (120일)", "1년 (240일)"], index=1, horizontal=True, key="mkt_period")
    m_days = 60 if "3개월" in m_period_label else (120 if "6개월" in m_period_label else 240)

    chart_tabs = st.tabs([f"📈 {lbl} 일봉 차트 & 상세 내역" for lbl in index_map.keys()])
    for t_obj, (lbl, idx_ticker) in zip(chart_tabs, index_map.items()):
        mkt = market_data_dict.get(lbl)
        with t_obj:
            if mkt is None:
                st.warning(f"{lbl} 데이터가 없습니다.")
                continue

            h1, h2 = st.columns([3, 1.2])
            with h1:
                st.markdown(f"#### 📈 {lbl} 일봉 차트 (출처: {mkt['source']})")
            with h2:
                if idx_ticker in ("KOSPI", "KOSDAQ"):
                    st.link_button(
                        f"🔗 네이버 증권 {lbl} 비교",
                        f"https://finance.naver.com/sise/sise_index.naver?code={idx_ticker}",
                        width="stretch",
                    )

            render_naver_chart_summary_bar(mkt["df"], currency="", is_kr_index=mkt["is_kr_index"])
            st.plotly_chart(draw_market_chart(mkt, days=m_days), width="stretch")

            st.markdown("**✅ 네이버 증권 일별 시세 1:1 대조표 (최근 5거래일)**")
            st.dataframe(build_recent_verify_table(mkt["df"], currency="", is_kr_index=mkt["is_kr_index"]), width="stretch", hide_index=True)

            d_col, f_col = st.columns(2)
            with d_col:
                st.markdown(f"**🔴 최근 {dist_window}거래일 대량 매도일 내역 (-0.2% 기준)**")
                if mkt["dist_info"]["records"]:
                    st.dataframe(pd.DataFrame(mkt["dist_info"]["records"]), width="stretch", hide_index=True)
                else:
                    st.success(f"최근 {dist_window}거래일 내 대량 매도일이 없습니다.")
            with f_col:
                st.markdown("**🟢 최근 45거래일 FTD (+1.7%↑ · 거래량↑) 탐지 내역**")
                if mkt["ftd_info"]["events"]:
                    ftd_df = pd.DataFrame(mkt["ftd_info"]["events"]).drop(columns=["dt", "is_valid", "post_dist_cnt"])
                    st.dataframe(ftd_df, width="stretch", hide_index=True)
                else:
                    st.info("최근 45거래일 내 FTD 신호가 감지되지 않았습니다.")

st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

# =========================================================
# 11. 메인 기능 4대 목차 네비게이션 (2 ~ 5번)
# =========================================================
if "active_section" not in st.session_state:
    st.session_state["active_section"] = 2

nav1, nav2, nav3, nav4 = st.columns(4)
with nav1:
    if st.button(
        "2️⃣  날짜별 강세 업종",
        type="primary" if st.session_state["active_section"] == 2 else "secondary",
        width="stretch",
    ):
        st.session_state["active_section"] = 2
        st.rerun()
with nav2:
    if st.button(
        "3️⃣  후보 종목 자동 추천",
        type="primary" if st.session_state["active_section"] == 3 else "secondary",
        width="stretch",
    ):
        st.session_state["active_section"] = 3
        st.rerun()
with nav3:
    if st.button(
        "4️⃣  종목 검증 · 보고서",
        type="primary" if st.session_state["active_section"] == 4 else "secondary",
        width="stretch",
    ):
        st.session_state["active_section"] = 4
        st.rerun()
with nav4:
    if st.button(
        "5️⃣  보유 종목 매도 점검",
        type="primary" if st.session_state["active_section"] == 5 else "secondary",
        width="stretch",
    ):
        st.session_state["active_section"] = 5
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
    results = []
    progress = st.progress(0, text="실제 종가 데이터 수집 및 추세추종 조건 분석 중...")
    total = len(stock_items)

    def _worker(item):
        if len(item) >= 5:
            code, name, mkt_lbl, mktcap_eok, trdval_eok = item[:5]
        else:
            code, name, mkt_lbl = item[:3]
            mktcap_eok, trdval_eok = 0.0, 0.0

        r = evaluate_stock(code, base_mkt_df, market=mkt_lbl)
        if not r:
            return None

        # KRX/모바일에서 거래대금이 없던 경우(직접입력/백업) 일봉 종가×거래량으로 보완 계산
        if currency_str == "원" and trdval_eok <= 0:
            last_row = r["df"].iloc[-1]
            trdval_eok = round(float(last_row["Close"] * last_row["Volume"]) / 1e8, 1)

        if r["above_50"] and r["above_200"] and r["rs_diff"] > 0 and r["breakout_vol"] and r["near_pivot"]:
            signal = "1. 🔥 돌파 매수 검토"
        elif r["above_50"] and r["above_200"] and r["rs_diff"] > 0 and r["good_base_depth"] and r["near_pivot"]:
            signal = "2. 👀 관심 (돌파 임박)"
        elif r["above_50"] and r["rs_diff"] > 0:
            signal = "3. 📈 강세 추세 유지"
        else:
            signal = "4. ⏸️ 조건 미달"

        row_dict = {
            "판정": signal,
            "종목명": name,
            "코드": code,
            "시장": mkt_lbl,
            "당일종가": round(r["close"], 0 if currency_str == "원" else 2),
            "등락률(%)": round(r["pct_change"], 2),
        }
        if currency_str == "원":
            row_dict["시가총액(억)"] = round(mktcap_eok, 0) if mktcap_eok > 0 else np.nan
            row_dict["거래대금(억)"] = round(trdval_eok, 0) if trdval_eok > 0 else np.nan
        row_dict.update({
            "거래량비율(%)": round(r["vol_ratio"] * 100, 0),
            "상대강도RS(%p)": round(r["rs_diff"], 1),
            "고점대비(%)": round(-r["drawdown"], 1),
            "베이스깊이(%)": round(r["max_base_depth"], 1),
            "거래량마름": "💧" if r["vol_dry_up"] else "-",
            "패턴 힌트": r["pattern_hint"],
        })
        return row_dict

    done = 0
    with ThreadPoolExecutor(max_workers=10) as ex:
        futures = {ex.submit(_worker, item): item for item in stock_items}
        for fut in as_completed(futures):
            done += 1
            res_row = fut.result()
            if res_row:
                results.append(res_row)
            progress.progress(done / total, text=f"추세추종 조건 정밀 스캔 중... ({done}/{total}개 완료)")
    progress.empty()
    return results


def _supports_pixel_col_width() -> bool:
    """Streamlit 1.46+ 에서 column_config 픽셀 단위 width 지원 여부 확인"""
    try:
        parts = [int(p) for p in str(st.__version__).split(".")[:2]]
        return (parts[0], parts[1]) >= (1, 46)
    except Exception:
        return False


def _w(px: int, fallback: str = "small"):
    return px if _supports_pixel_col_width() else fallback


def _short_signal_label(sig: str) -> str:
    if sig.startswith("1."):
        return "1. 🔥돌파"
    if sig.startswith("2."):
        return "2. 👀임박"
    if sig.startswith("3."):
        return "3. 📈강세"
    return "4. ⏸️미달"


def _short_market_label(mkt: str) -> str:
    m = str(mkt).upper()
    if m == "KOSPI":
        return "코스피"
    if m == "KOSDAQ":
        return "코스닥"
    return m


def _short_pattern_hint(hint: str) -> str:
    h = str(hint)
    if "HTF" in h:
        return "HTF 후보"
    if "VCP" in h:
        return "VCP 타이트"
    if "CWH" in h:
        return "CWH/DB"
    if "50일" in h:
        return "50일 반등"
    return "형성중"


def build_compact_scan_display(view_df: pd.DataFrame, is_kr: bool) -> tuple:
    """
    좌우 스크롤 없이 한 화면에 모든 핵심 지표가 들어오도록
    압축 라벨·비율 최적화된 표시용 DataFrame과 column_config 생성.
    """
    disp = pd.DataFrame(index=view_df.index)
    disp["판정"] = view_df["판정"].map(_short_signal_label)
    disp["종목명"] = view_df["종목명"]
    disp["시장"] = view_df["시장"].map(_short_market_label)
    disp["종가"] = view_df["당일종가"]
    disp["등락%"] = view_df["등락률(%)"]

    if is_kr and "시가총액(억)" in view_df.columns:
        disp["시총(억)"] = view_df["시가총액(억)"]
        disp["대금(억)"] = view_df["거래대금(억)"]

    disp["거래%"] = view_df["거래량비율(%)"]
    disp["RS"] = view_df["상대강도RS(%p)"]
    disp["고점比"] = view_df["고점대비(%)"]
    disp["베이스"] = view_df["베이스깊이(%)"]
    disp["마름"] = view_df["거래량마름"]
    disp["패턴"] = view_df["패턴 힌트"].map(_short_pattern_hint)

    price_fmt = "localized" if (is_kr and _supports_pixel_col_width()) else ("%.0f" if is_kr else "%.2f")
    int_fmt = "localized" if _supports_pixel_col_width() else "%.0f"

    col_cfg = {
        "판정": st.column_config.TextColumn("판정", width=_w(74, "small")),
        "종목명": st.column_config.TextColumn("종목명", width=_w(118, "medium")),
        "시장": st.column_config.TextColumn("시장", width=_w(52, "small")),
        "종가": st.column_config.NumberColumn("종가", format=price_fmt, width=_w(76, "small")),
        "등락%": st.column_config.NumberColumn("등락%", format="%.2f%%", width=_w(62, "small")),
        "거래%": st.column_config.NumberColumn("거래%", format="%.0f%%", width=_w(56, "small")),
        "RS": st.column_config.NumberColumn("RS(%p)", format="%.1f", width=_w(64, "small")),
        "고점比": st.column_config.NumberColumn("고점比", format="%.1f%%", width=_w(58, "small")),
        "베이스": st.column_config.NumberColumn("베이스", format="%.1f%%", width=_w(58, "small")),
        "마름": st.column_config.TextColumn("마름", width=_w(42, "small")),
        "패턴": st.column_config.TextColumn("패턴", width=_w(84, "small")),
    }
    if is_kr and "시총(억)" in disp.columns:
        col_cfg["시총(억)"] = st.column_config.NumberColumn("시총(억)", format=int_fmt, width=_w(74, "small"))
        col_cfg["대금(억)"] = st.column_config.NumberColumn("대금(억)", format=int_fmt, width=_w(66, "small"))

    return disp, col_cfg


def render_stock_verification_workspace(
    target_code: str,
    stock_name: str,
    stock_mkt: str,
    base_mkt: dict,
    currency: str,
    total_capital: float,
    risk_pct: float,
    stop_loss_pct: float,
    dist_window: int,
    pivot_price: float = 0.0,
    peg_val: float = 0.0,
    key_prefix: str = "sec4",
):
    """
    [섹션 3 추천종목 클릭 즉시 검증] 및 [섹션 4 개별 종목 검증] 공용 정밀 검증 · 보고서 생성 워크스페이스.
    실시간 시세·PER·시가배당률 · 일봉 차트 · 구 네이버 기업실적분석 · 13개 체크리스트 · 포지션 사이징 · PDF/HTML 보고서 출력.
    """
    res = evaluate_stock(target_code, base_mkt["df"], market=stock_mkt)
    if res is None:
        st.error(f"{stock_name} ({target_code})의 일봉 데이터를 불러오지 못했습니다.")
        return

    buy_price = pivot_price if pivot_price > 0 else res["close"]
    stop_price = buy_price * (1 - stop_loss_pct / 100)
    target1_price = buy_price * 1.20

    max_risk_amt = total_capital * (risk_pct / 100)
    loss_per_share = buy_price - stop_price
    base_shares = int(max_risk_amt // loss_per_share) if loss_per_share > 0 else 0
    peg_mult, peg_desc = get_peg_allocation(peg_val)
    final_shares = int(base_shares * peg_mult)
    final_invest = final_shares * buy_price

    # 1) 실시간 시세 · PER · 시가배당률 · 핵심 투자지표 별도 패널
    rt_info, val_info = render_realtime_valuation_panel(
        target_code, stock_name, currency, res["close"], res["pct_change"],
        panel_key=key_prefix, df_fallback=res["df"]
    )

    # 2) 추세추종 핵심 기술적 지표 4단 KPI
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("일봉 기준 종가", f"{fmt_price(res['close'], currency)} {currency}", f"{res['pct_change']:+.2f}% ({res['date']})")
    k2.metric("상대강도 RS (60일)", f"{res['rs_diff']:+.1f}%p", "강세 주도주 ✅" if res["rs_diff"] > 0 else "시장 대비 약세 ❌")
    k3.metric(
        "거래량 비율 (50일 평균比)",
        f"{res['vol_ratio']*100:.0f}%",
        "돌파 거래량 150%↑ 🔥" if res["breakout_vol"] else ("거래량 마름 💧" if res["vol_dry_up"] else "보통")
    )
    k4.metric("12주 고점 대비", f"-{res['drawdown']:.1f}%", f"최대 베이스 깊이 {res['max_base_depth']:.1f}%")

    ch_top1, ch_top2, ch_top3 = st.columns([2.2, 1.5, 1.1])
    with ch_top1:
        st.markdown(f"#### 📊 {stock_name} ({target_code}) 일봉 차트")
    with ch_top2:
        s_period_label = st.radio(
            "기간", ["3개월", "6개월", "1년"], index=1, horizontal=True,
            key=f"{key_prefix}_stk_period_{target_code}", label_visibility="collapsed"
        )
        s_days = 60 if s_period_label == "3개월" else (120 if s_period_label == "6개월" else 240)
    with ch_top3:
        if re.match(r"^\d{6}$", target_code):
            st.link_button(
                "🔗 네이버 증권 비교",
                f"https://finance.naver.com/item/main.naver?code={target_code}",
                width="stretch",
            )
        elif val_info.get("reuters_code"):
            st.link_button(
                "🔗 네이버 해외주식",
                f"https://m.stock.naver.com/worldstock/stock/{val_info['reuters_code']}/total",
                width="stretch",
            )

    render_naver_chart_summary_bar(res["df"], currency=currency, is_kr_index=False)
    st.caption(f"🔎 **자동 패턴 보조 힌트:** {res['pattern_hint']} &nbsp;|&nbsp; **데이터 출처:** {res['source']} ({res['date']})")

    stock_fig = draw_stock_chart(
        res["df"], currency=currency, days=s_days,
        buy_price=buy_price, stop_price=stop_price, target1_price=target1_price
    )
    st.plotly_chart(stock_fig, width="stretch")

    with st.expander("✅ 네이버 증권 일별 시세 1:1 대조표 (최근 5거래일 원본 수치 보기)", expanded=False):
        st.dataframe(build_recent_verify_table(res["df"], currency=currency, is_kr_index=False), width="stretch", hide_index=True)

    # 3) 예전 네이버금융 버전 기업실적분석 표 (연간 4개 + 분기 6개 · 16개 주요재무정보)
    with st.spinner("기업실적분석(연간·분기 주요재무정보)을 불러오는 중..."):
        if re.match(r"^\d{6}$", target_code):
            fin_data = fetch_kr_classic_financials(target_code)
        else:
            fin_data = fetch_us_classic_financials(target_code)

    if fin_data:
        st.markdown(build_classic_naver_financials_html(fin_data, target_code=target_code, show_header=True), unsafe_allow_html=True)
    else:
        st.info("ℹ️ 이 종목의 기업실적분석(재무제표) 데이터를 불러오지 못했습니다. (ETF·신규상장·일시적 통신 지연일 수 있습니다.)")

    left_col, right_col = st.columns([1.25, 1])
    with left_col:
        st.subheader("✅ 매수 전 13개 필수 체크리스트")
        m_sector = st.checkbox("4. [수동] 현재 돈이 몰리는 강세 업종(2번 목차 확인)에 속하는가?", value=True, key=f"{key_prefix}_m_sec_{target_code}")
        m_watch = st.checkbox("6. [수동] 관심 종목 리스트에 미리 등록했고 등록 이유가 유효한가?", value=True, key=f"{key_prefix}_m_wat_{target_code}")
        m_pattern = st.checkbox("9. [수동] 위 실제 차트에서 매수 패턴(CWH·VCP·DB·HTF·50일선 반등)이 완성됐는가?", value=False, key=f"{key_prefix}_m_pat_{target_code}")
        m_reserve = st.checkbox("13. [수동] 증권 앱에 손절 예약 주문을 설정했는가(또는 설정할 예정인가)?", value=False, key=f"{key_prefix}_m_res_{target_code}")

        peg_ok = (peg_val == 0.0) or (peg_val < 2.0)
        checklist_rows = [
            {"no": 1, "구분": "시장 환경", "항목": "지수가 50일선 위에 있는가?", "통과": base_mkt["above_ma50"], "근거": f"지수 {base_mkt['close']:,.1f} vs 50일선 {base_mkt['ma50']:,.1f}"},
            {"no": 2, "구분": "시장 환경", "항목": "지수 50·200일선 기울기가 상향인가?", "통과": base_mkt["slope_ma50"] and base_mkt["slope_ma200"], "근거": f"50일({'↗' if base_mkt['slope_ma50'] else '↘'}) / 200일({'↗' if base_mkt['slope_ma200'] else '↘'})"},
            {"no": 3, "구분": "시장 환경", "항목": f"최근 {dist_window}거래일 대량매도일 2회 이하인가?", "통과": base_mkt["dist_days"] <= 2, "근거": f"누적 {base_mkt['dist_days']}회"},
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

        user_memo = st.text_area(
            "📝 분석 보고서에 넣을 메모 (선택)",
            placeholder="예: 업종 1등주, 50일선 지지 후 VCP 타이트 구간 형성 중",
            height=85,
            key=f"{key_prefix}_memo_{target_code}",
        )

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
            checklist_rows, sizing_dict, stock_fig, user_memo,
            val_info=val_info, fin_data=fin_data
        )

        st.subheader("📄 종목 분석 보고서 출력")
        st.caption("HTML 보고서를 내려받아 브라우저에서 연 뒤 우측 상단 'PDF로 인쇄/저장'을 누르면 실제 차트+기업실적 포함 PDF가 저장됩니다.")
        b1, b2 = st.columns(2)
        with b1:
            st.download_button(
                label="📥 차트 포함 보고서 (.html / PDF)",
                data=html_rep.encode("utf-8"),
                file_name=f"report_{stock_name}_{res['date']}.html",
                mime="text/html",
                type="primary",
                width="stretch",
                key=f"{key_prefix}_dl_html_{target_code}",
            )
        with b2:
            st.download_button(
                label="📝 텍스트 보고서 (.md)",
                data=md_rep.encode("utf-8"),
                file_name=f"report_{stock_name}_{res['date']}.md",
                mime="text/markdown",
                width="stretch",
                key=f"{key_prefix}_dl_md_{target_code}",
            )


# =========================================================
# [섹션 2] 날짜별 · 기간별 강세 업종 분석 (신규)
# =========================================================
if st.session_state["active_section"] == 2:
    render_section_header(2, "날짜별 · 기간별 강세 업종 분석", "책 4장 기준 · 최근 10거래일 날짜별 강세 업종 + 1~3개월 주도 업종 순위")

    if base_mkt is None:
        st.error("시장 지수 데이터를 불러올 수 없어 업종 분석을 진행할 수 없습니다.")
    else:
        with st.spinner("주요 업종 대표 ETF 일봉 데이터를 불러와 날짜별 강세 업종을 계산하는 중..."):
            sec_data = analyze_strong_sectors(
                is_kr=is_korean_market,
                mkt_ret_20=base_mkt["mkt_ret_20"],
                mkt_ret_60=base_mkt["mkt_ret_60"],
            )

        if sec_data is None:
            st.error("업종 데이터를 불러오지 못했습니다. 잠시 후 새로고침해 주세요.")
        else:
            sum_df = sec_data["summary_df"]
            by_date_df = sec_data["by_date_df"]
            daily_mat = sec_data["daily_matrix_df"]
            cum60_df = sec_data["cum60_df"]

            # 상단 핵심 요약 카드 (3개월 1위, 1개월 1위, 당일 1위)
            top_3m = sum_df.sort_values("3개월(%)", ascending=False).iloc[0]
            top_1m = sum_df.sort_values("1개월(%)", ascending=False).iloc[0]
            top_1d = sum_df.sort_values("당일(%)", ascending=False).iloc[0]
            strong_cnt = int((sum_df["상태"] == "🔥 주도 강세").sum())

            sc1, sc2, sc3, sc4 = st.columns(4)
            sc1.metric("🏆 3개월 최강 업종", top_3m["업종"], f"{top_3m['3개월(%)']:+.1f}% (RS {top_3m['3개월 RS(%p)']:+.1f}%p)")
            sc2.metric("🔥 1개월 최강 업종", top_1m["업종"], f"{top_1m['1개월(%)']:+.1f}%")
            sc3.metric("⚡ 당일 최강 업종", top_1d["업종"], f"{top_1d['당일(%)']:+.2f}%")
            sc4.metric("주도 강세 업종 수", f"{strong_cnt}개 / {len(sum_df)}개", "50일선 위 · 1M↑ · RS+")

            st.markdown("#### 📅 최근 10거래일 날짜별 강세 업종 TOP 3")
            st.caption("매일 어떤 업종으로 자금이 쏠렸는지 날짜별로 한눈에 확인할 수 있습니다. (업종 대표 ETF 실제 종가 기준)")
            st.dataframe(by_date_df, width="stretch", hide_index=True)

            s_tab1, s_tab2, s_tab3 = st.tabs([
                "🎨 날짜별 업종 등락률 히트맵 (최근 10일)",
                "📊 1~3개월 주도 업종 전체 순위표",
                "📈 최근 60거래일 상위 6개 업종 추이 차트",
            ])
            with s_tab1:
                st.caption("빨간색이 진할수록 해당 날짜에 강하게 오른 업종, 파란색이 진할수록 하락한 업종입니다. (3개월 강세순 정렬)")
                st.plotly_chart(draw_sector_heatmap(daily_mat, sum_df["업종"].tolist()), width="stretch")
            with s_tab2:
                st.caption("책 4장 원칙: 1~3개월 수익률 상위권이면서 50일선 위·지수 대비 RS 플러스인 업종에서 1등 종목을 찾으세요.")
                st.dataframe(sum_df, width="stretch", hide_index=True, height=460)
            with s_tab3:
                top6 = sum_df["업종"].head(6).tolist()
                st.caption(f"최근 3개월 누적 수익률 상위 6개 업종 비교: {', '.join(top6)}")
                st.plotly_chart(draw_sector_trend_chart(cum60_df, top6), width="stretch")


# =========================================================
# [섹션 3] 당일 종가 추세추종 후보 자동 추천 (KRX 전종목 시총·거래대금 연동)
# =========================================================
elif st.session_state["active_section"] == 3:
    render_section_header(3, "당일 종가 추세추종 후보 자동 추천", "KRX 코스피·코스닥 전체 중 시가총액 · 거래대금 상위 자동 선별 → 추세추종 정밀 스캔")

    if base_mkt is None:
        st.error("시장 지수 데이터를 불러올 수 없어 스캔을 실행할 수 없습니다.")
    else:
        st.info(
            "💡 **KRX 전종목 연동 스캔 방식:** 코스피·코스닥 전체(약 2,500개)에서 ETF·스팩·우선주를 제외하고 "
            "**최소 시가총액·최소 거래대금 기준을 통과한 종목 중 선택한 순위(거래대금/시총/복합) 상위 N개**를 뽑아 "
            "50·200일선, 상대강도(RS), 베이스 깊이, 돌파 거래량을 정밀 검사합니다."
        )

        if is_korean_market:
            r1c1, r1c2, r1c3 = st.columns([2.1, 1.1, 1.2])
            with r1c1:
                scan_mode = st.selectbox(
                    "선별(정렬) 기준 선택",
                    [
                        "💰 거래대금 상위 (돈이 몰리는 종목 — 추천)",
                        "🏢 시가총액 상위 (대형·주도주)",
                        "🔥 시총 + 거래대금 복합 상위 (규모·유동성 균형)",
                        "📈 당일 상승률 상위 (최소 시총·거래대금 충족)",
                        "✏️ 내 관심 종목만 직접 입력해서 스캔",
                    ],
                    key="kr_scan_mode",
                )
            with r1c2:
                scope_label = st.selectbox(
                    "대상 시장 범위",
                    ["코스피 + 코스닥 전체", "코스피(KOSPI)만", "코스닥(KOSDAQ)만"],
                    key="kr_scope_select",
                    disabled=("직접 입력" in scan_mode),
                )
                market_scope = "ALL" if "전체" in scope_label else ("KOSPI" if "KOSPI" in scope_label else "KOSDAQ")
            with r1c3:
                max_scan_n = st.slider(
                    "상위 검토 종목 수",
                    min_value=20, max_value=150, value=50, step=10,
                    disabled=("직접 입력" in scan_mode),
                    help="KRX 필터 통과 종목 중 상위 N개를 추세추종 정밀 검사합니다. (50개 약 5~8초, 100개 약 12~15초)",
                )

            r2c1, r2c2, r2c3 = st.columns([1.4, 1.4, 1.6])
            with r2c1:
                min_mktcap_eok = st.number_input(
                    "최소 시가총액 필터 (억원)",
                    min_value=0, max_value=100000, value=3000, step=500,
                    disabled=("직접 입력" in scan_mode),
                    help="잡주 제외용. 예: 3,000억원 이상(중·대형주 중심), 1,000억원(중소형주 포함), 0(전체)",
                )
            with r2c2:
                min_trdval_eok = st.number_input(
                    "최소 당일 거래대금 필터 (억원)",
                    min_value=0, max_value=5000, value=100, step=50,
                    disabled=("직접 입력" in scan_mode),
                    help="유동성 확보용. 예: 100억원 이상(기관·외국인 수급 종목)",
                )
            with r2c3:
                st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
                run_scan_btn = st.button("🚀 KRX 시총·거래대금 상위 스캔 실행", type="primary", width="stretch")
        else:
            opt_c1, opt_c2, opt_c3 = st.columns([2.2, 1.2, 1.2])
            with opt_c1:
                scan_mode = st.selectbox(
                    "자동 스캔 대상 선택",
                    [
                        "🔥 미국 S&P500·나스닥 대표 주도주 40개 자동 스캔",
                        "✏️ 내 관심 종목만 직접 입력해서 스캔",
                    ],
                    key="us_scan_mode",
                )
            with opt_c2:
                max_scan_n = st.slider(
                    "상위 검토 종목 수",
                    min_value=20, max_value=40, value=40, step=10,
                    disabled=("직접 입력" in scan_mode),
                )
            with opt_c3:
                st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
                run_scan_btn = st.button("🚀 자동 스캔 & 후보 추천 실행", type="primary", width="stretch")
            market_scope, min_mktcap_eok, min_trdval_eok = "USA", 0, 0

        manual_input_str = ""
        if "직접 입력" in scan_mode:
            manual_input_str = st.text_area(
                "직접 스캔할 종목명 (쉼표로 구분)",
                value="삼성전자, SK하이닉스, 네이버, 한화에어로스페이스, HD현대일렉트릭, 알테오젠" if is_korean_market else "엔비디아, 애플, 팔란티어, 브로드컴, 테슬라",
                height=72,
            )

        if run_scan_btn:
            meta_info = {
                "source_label": "",
                "tier": "MANUAL",
                "total_universe": 0,
                "filtered_count": 0,
                "trd_dd": base_mkt["date"],
                "warn_reason": "",
                "relaxed_note": "",
                "preview_df": pd.DataFrame(),
            }
            if "직접 입력" in scan_mode:
                raw_items = [t.strip() for t in manual_input_str.split(",") if t.strip()]
                target_items = []
                for q in raw_items:
                    cands = search_stock_candidates(q, prefer_korean=is_korean_market)
                    if cands:
                        c0 = cands[0]
                        target_items.append((c0["code"], c0["name"], c0["market"], 0.0, 0.0))
                meta_info["source_label"] = f"직접 입력한 {len(target_items)}개 종목"
                meta_info["total_universe"] = len(target_items)
                meta_info["filtered_count"] = len(target_items)
            elif is_korean_market:
                if "거래대금 상위" in scan_mode:
                    mode_key = "거래대금상위"
                elif "시가총액 상위" in scan_mode:
                    mode_key = "시가총액상위"
                elif "복합" in scan_mode:
                    mode_key = "시총+거래대금복합"
                else:
                    mode_key = "상승률상위"

                with st.spinner("KRX 코스피·코스닥 전종목 시가총액·거래대금 데이터를 불러오는 중..."):
                    target_items, meta_info = fetch_kr_auto_universe(
                        mode=mode_key,
                        market_scope=market_scope,
                        min_mktcap_eok=int(min_mktcap_eok),
                        min_trdval_eok=int(min_trdval_eok),
                        max_count=int(max_scan_n),
                        target_date=base_mkt["date"],
                    )
            else:
                target_items = [(c, n, m, 0.0, 0.0) for c, n, m in US_AUTO_POOL[:max_scan_n]]
                meta_info["source_label"] = f"미국 대표 주도주 {len(target_items)}개 자동 수집"
                meta_info["tier"] = "US_POOL"
                meta_info["total_universe"] = len(target_items)
                meta_info["filtered_count"] = len(target_items)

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
                    st.session_state[f"scan_meta_{mkt_key}"] = meta_info
                    st.session_state[f"scan_run_id_{mkt_key}"] = st.session_state.get(f"scan_run_id_{mkt_key}", 0) + 1
                    st.session_state[f"scan_active_stock_{mkt_key}"] = None
                    st.session_state[f"scan_tbl_prev_{mkt_key}"] = []
                else:
                    st.error("종목 시세를 불러오지 못했습니다. 잠시 후 다시 시도해 주세요.")

        if f"scan_results_{mkt_key}" in st.session_state:
            scan_df = st.session_state[f"scan_results_{mkt_key}"]
            meta_info = st.session_state.get(f"scan_meta_{mkt_key}", {})
            tier = meta_info.get("tier", "")
            warn_reason = meta_info.get("warn_reason", "")
            relaxed_note = meta_info.get("relaxed_note", "")

            if tier == "KRX":
                st.success(f"✅ **KRX 공식 전종목 데이터 연동 성공** (기준 영업일: {meta_info.get('trd_dd', base_mkt['date'])})")
            elif tier == "NAVER_MOBILE":
                st.info(f"ℹ️ **2순위 네이버 모바일 시총·거래 상위 풀 사용:** {warn_reason}")
            elif tier == "FALLBACK":
                st.warning(f"⚠️ **자동 백업 풀로 스캔되었습니다:** {warn_reason}")

            if relaxed_note:
                st.caption(f"🔎 {relaxed_note}")

            c_brk = int((scan_df["판정"] == "1. 🔥 돌파 매수 검토").sum())
            c_watch = int((scan_df["판정"] == "2. 👀 관심 (돌파 임박)").sum())
            c_strong = int((scan_df["판정"] == "3. 📈 강세 추세 유지").sum())

            st.caption(f"📌 스캔 출처: **{meta_info.get('source_label', '')}** (정밀 분석 완료: **{len(scan_df)}개 종목**)")
            s1, s2, s3, s4 = st.columns(4)
            s1.metric("🔥 돌파 매수 검토", f"{c_brk}개", "거래량 150%↑ · 고점 인접")
            s2.metric("👀 돌파 임박 관심주", f"{c_watch}개", "50·200일선 위 · 좋은 베이스")
            s3.metric("📈 강세 추세 유지", f"{c_strong}개", "50일선 위 · RS 플러스")
            s4.metric("정밀 스캔 완료", f"{len(scan_df)}개", f"전체 모집단 {meta_info.get('total_universe', len(scan_df)):,}개")

            flt_c1, flt_c2 = st.columns([1.8, 2.6])
            with flt_c1:
                only_top = st.checkbox("추천 후보(🔥 돌파 · 👀 돌파 임박 · 📈 강세)만 추려서 보기", value=True, key=f"only_top_{mkt_key}")
            with flt_c2:
                st.caption("👆 표에서 종목 **왼쪽 체크박스**를 누르거나 위 핵심 후보 버튼을 클릭하면 **아래에 정밀 검증 · 보고서가 바로 열립니다**.")

            view_df = scan_df[scan_df["판정"] != "4. ⏸️ 조건 미달"] if only_top else scan_df
            if view_df.empty:
                st.info("현재 선택한 필터에 해당하는 후보가 없어 전체 결과를 표시합니다.")
                view_df = scan_df
            view_df = view_df.reset_index(drop=True)

            # 핵심 우선 후보(🔥 돌파 · 👀 임박) 원클릭 바로가기 버튼 바 (최대 10개)
            priority_df = view_df[view_df["판정"].str.startswith(("1.", "2."))].head(10)
            active_stock = st.session_state.get(f"scan_active_stock_{mkt_key}")
            if not priority_df.empty:
                st.caption("⚡ **핵심 우선 후보 원클릭 바로 검증** (🔥 돌파 · 👀 임박)")
                p_cols = st.columns(min(len(priority_df), 5))
                for idx_p, (_, prow) in enumerate(priority_df.iterrows()):
                    icon_p = "🔥" if str(prow["판정"]).startswith("1.") else "👀"
                    is_cur_p = bool(active_stock and active_stock.get("code") == prow["코드"])
                    with p_cols[idx_p % 5]:
                        if st.button(
                            f"{icon_p} {prow['종목명']}",
                            key=f"qpick_{mkt_key}_{prow['코드']}",
                            type="primary" if is_cur_p else "secondary",
                            width="stretch",
                        ):
                            st.session_state[f"scan_active_stock_{mkt_key}"] = {
                                "code": prow["코드"],
                                "name": prow["종목명"],
                                "market": prow["시장"],
                            }
                            st.rerun()

            # 좌우 스크롤 없는 비율 최적화 추천 후보 테이블 + 행 클릭 즉시 검증
            disp_df, col_cfg = build_compact_scan_display(view_df, is_kr=is_korean_market)
            scan_run_id = st.session_state.get(f"scan_run_id_{mkt_key}", 0)
            tbl_reset_id = st.session_state.get(f"scan_tbl_reset_{mkt_key}", 0)
            tbl_key = f"scan_tbl_{mkt_key}_{scan_run_id}_{tbl_reset_id}_{int(only_top)}"

            try:
                tbl_event = st.dataframe(
                    disp_df,
                    width="stretch",
                    hide_index=True,
                    height=430,
                    on_select="rerun",
                    selection_mode="single-row",
                    column_config=col_cfg,
                    key=tbl_key,
                )
                sel_rows = list(tbl_event.selection.rows) if (tbl_event and hasattr(tbl_event, "selection")) else []
            except TypeError:
                # 구버전 Streamlit 폴백
                st.dataframe(disp_df, width="stretch", hide_index=True, height=430, column_config=col_cfg)
                sel_rows = []

            prev_rows = st.session_state.get(f"scan_tbl_prev_{mkt_key}", [])
            if sel_rows != prev_rows:
                st.session_state[f"scan_tbl_prev_{mkt_key}"] = list(sel_rows)
                if sel_rows and sel_rows[0] < len(view_df):
                    chosen = view_df.iloc[sel_rows[0]]
                    st.session_state[f"scan_active_stock_{mkt_key}"] = {
                        "code": chosen["코드"],
                        "name": chosen["종목명"],
                        "market": chosen["시장"],
                    }
                elif not sel_rows:
                    st.session_state[f"scan_active_stock_{mkt_key}"] = None

            # 선택한 추천 종목이 있으면 표 바로 아래에 정밀 검증 · 기업실적 · 보고서 생성 즉시 표시!
            active_stock = st.session_state.get(f"scan_active_stock_{mkt_key}")
            if active_stock:
                st.markdown(
                    f"""
                    <div class="inline-verify-banner">
                      <div>
                        <div class="iv-title">🔍 선택 종목 즉시 정밀 검증 · 보고서 생성 — {active_stock['name']} ({active_stock['code']} · {active_stock['market']})</div>
                        <div class="iv-sub">위 목록에서 다른 종목을 클릭하면 이 화면이 즉시 전환됩니다.</div>
                      </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                ctrl1, ctrl2, ctrl3, ctrl4 = st.columns([1.3, 1.3, 1.1, 0.9])
                with ctrl1:
                    inline_pivot = st.number_input(
                        f"돌파 매수 기준가 (0=종가, {currency})",
                        min_value=0.0, value=0.0,
                        key=f"inl_pivot_{mkt_key}_{active_stock['code']}",
                    )
                with ctrl2:
                    inline_peg = st.number_input(
                        "PEG 수치 (0=미입력)",
                        min_value=0.0, max_value=10.0, value=0.0, step=0.1,
                        key=f"inl_peg_{mkt_key}_{active_stock['code']}",
                    )
                with ctrl3:
                    st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
                    if st.button("🔎 4번 화면으로 크게 보기", key=f"open_sec4_{mkt_key}_{active_stock['code']}", width="stretch"):
                        st.session_state[f"selected_stock_{mkt_key}"] = active_stock["name"]
                        st.session_state[f"tab1_{mkt_key}_query"] = active_stock["name"]
                        st.session_state["active_section"] = 4
                        st.rerun()
                with ctrl4:
                    st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
                    if st.button("✖️ 닫기", key=f"close_inl_{mkt_key}_{active_stock['code']}", width="stretch"):
                        st.session_state[f"scan_active_stock_{mkt_key}"] = None
                        st.session_state[f"scan_tbl_prev_{mkt_key}"] = []
                        st.session_state[f"scan_tbl_reset_{mkt_key}"] = tbl_reset_id + 1
                        st.rerun()

                render_stock_verification_workspace(
                    target_code=active_stock["code"],
                    stock_name=active_stock["name"],
                    stock_mkt=active_stock["market"],
                    base_mkt=base_mkt,
                    currency=currency,
                    total_capital=total_capital,
                    risk_pct=risk_pct,
                    stop_loss_pct=stop_loss_pct,
                    dist_window=dist_window,
                    pivot_price=inline_pivot,
                    peg_val=inline_peg,
                    key_prefix=f"inl_{mkt_key}",
                )
            else:
                st.info("👆 위 추천 후보 표에서 종목의 **왼쪽 체크박스**를 클릭하면, 하단 검색 없이 이 자리에 **실시간 시세 · PER · 시가배당률 · 차트 · 기업실적분석 · 13개 체크리스트 · PDF 보고서**가 바로 열립니다.")

            preview_df = meta_info.get("preview_df", pd.DataFrame())
            if isinstance(preview_df, pd.DataFrame) and not preview_df.empty:
                with st.expander(f"📋 1차 선별된 시총·거래대금 상위 {len(preview_df)}개 원본 목록 보기 ({meta_info.get('tier', '')})", expanded=False):
                    disp_prev = preview_df[["code", "name", "market", "close", "fluc_rt", "mktcap_eok", "trdval_eok"]].rename(
                        columns={
                            "code": "코드", "name": "종목명", "market": "시장",
                            "close": "종가(원)", "fluc_rt": "등락률(%)",
                            "mktcap_eok": "시가총액(억)", "trdval_eok": "거래대금(억)",
                        }
                    )
                    st.dataframe(disp_prev, width="stretch", hide_index=True)
        else:
            st.info("👆 위 **[🚀 KRX 시총·거래대금 상위 스캔 실행]** 버튼을 누르시면 코스피·코스닥 전종목에서 시가총액·거래대금 상위 종목을 먼저 선별한 뒤 추세추종 후보를 자동으로 추천해 드립니다.")


# =========================================================
# [섹션 4] 종목명 검색 · 13개 조건 검증 · 보고서 출력
# =========================================================
elif st.session_state["active_section"] == 4:
    render_section_header(4, "종목명 검색 · 실시간 · 기업실적분석 · 보고서", "실시간 시세 · PER · 시가배당률 · 구 네이버 기업실적분석 · PDF 보고서")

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
            render_stock_verification_workspace(
                target_code=picked_stock["code"],
                stock_name=picked_stock["name"],
                stock_mkt=picked_stock["market"],
                base_mkt=base_mkt,
                currency=currency,
                total_capital=total_capital,
                risk_pct=risk_pct,
                stop_loss_pct=stop_loss_pct,
                dist_window=dist_window,
                pivot_price=pivot_price,
                peg_val=peg_val,
                key_prefix=f"sec4_{mkt_key}",
            )


# =========================================================
# [섹션 5] 보유 종목 매도 · 추세 약화 · 천장 신호 점검
# =========================================================
elif st.session_state["active_section"] == 5:
    render_section_header(5, "보유 종목 매도 · 추세 약화 · 천장 신호 점검", "손절선(-7–10%) · 20/50일선 · 5대 약화 신호 · 7대 천장 신호")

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
            h_rt, h_val = render_realtime_valuation_panel(
                hold_picked["code"], hold_picked["name"], currency, h_res["close"], h_res["pct_change"],
                panel_key="sec5", df_fallback=h_res["df"]
            )
            cur_eval_price = h_rt["price"] if h_rt.get("ok") else h_res["close"]
            ref_entry = entry_price if entry_price > 0 else cur_eval_price
            profit_pct = (cur_eval_price - ref_entry) / ref_entry * 100

            m1, m2, m3 = st.columns(3)
            m1.metric("현재가 / 수익률", f"{fmt_price(cur_eval_price, currency)} {currency}", f"{profit_pct:+.2f}%" if entry_price > 0 else "평균 매수가 입력 시 계산")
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
            render_naver_chart_summary_bar(h_res["df"], currency=currency, is_kr_index=False)
            st.plotly_chart(
                draw_stock_chart(h_res["df"], currency=currency, days=120, buy_price=entry_price if entry_price > 0 else None),
                width="stretch"
            )

            with st.expander("📊 보유 종목 기업실적분석 (구 네이버금융 버전) 펼쳐보기", expanded=False):
                h_fin = (
                    fetch_kr_classic_financials(hold_picked["code"])
                    if re.match(r"^\d{6}$", hold_picked["code"])
                    else fetch_us_classic_financials(hold_picked["code"])
                )
                if h_fin:
                    st.markdown(build_classic_naver_financials_html(h_fin, target_code=hold_picked["code"], show_header=True), unsafe_allow_html=True)
                else:
                    st.info("기업실적분석 데이터를 불러오지 못했습니다.")
