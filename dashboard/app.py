import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import efinance as ef
from pathlib import Path
from datetime import datetime, timedelta
import time

HOLDING_FILE = Path("/Users/liling/Desktop/我的持仓.csv")
WATCH_FILE = Path("/Users/liling/Desktop/我的股票数据.md")

st.set_page_config(
    page_title="股票持仓管理",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
<style>
    .metric-card {
        background-color: #f0f2f6;
        border-radius: 10px;
        padding: 20px;
        margin: 10px 0;
    }
    .stMetric > div {
        font-size: 1.1rem;
    }
</style>
""",
    unsafe_allow_html=True,
)


@st.cache_data(ttl=300)
def get_realtime_quotes(codes):
    results = {}
    for code in codes:
        try:
            clean_code = code.replace(".SS", "").replace(".SZ", "").replace(".HK", "")
            df = ef.stock.get_quote_snapshot(clean_code)
            if df is not None and len(df) > 0:
                data = dict(zip(df["项目"], df["值"]))
                results[code] = data
        except:
            pass
        time.sleep(0.3)
    return results


@st.cache_data(ttl=300)
def get_stock_prices(codes):
    prices = {}
    for code in codes:
        try:
            clean_code = code.replace(".SS", "").replace(".SZ", "").replace(".HK", "")
            df = ef.stock.get_quote_snapshot(clean_code)
            if df is not None and len(df) > 0:
                data = dict(zip(df["项目"], df["值"]))
                prices[code] = {
                    "current": float(data.get("今开", 0) or 0),
                    "change_pct": float(
                        str(data.get("涨跌幅", "0%")).replace("%", "") or 0
                    ),
                }
        except:
            pass
        time.sleep(0.2)
    return prices


def load_holdings():
    if HOLDING_FILE.exists():
        return pd.read_csv(HOLDING_FILE)
    return pd.DataFrame()


def parse_watchlist():
    watchlist = {"A股": [], "港股": [], "美股": []}
    if WATCH_FILE.exists():
        content = WATCH_FILE.read_text()
        lines = content.split("\n")
        current_section = None
        for line in lines:
            if "## 美股" in line:
                current_section = "美股"
            elif "## 港股" in line:
                current_section = "港股"
            elif "## A股" in line and "全部" not in line:
                current_section = "A股"
            elif line.startswith("- ") and current_section:
                parts = line[2:].split(" - ")
                if len(parts) >= 2:
                    code = parts[0].strip()
                    name = parts[1].strip() if len(parts) > 1 else ""
                    watchlist[current_section].append({"code": code, "name": name})
    return watchlist


def main():
    st.sidebar.title("📊 股票持仓管理")
    page = st.sidebar.radio(
        "选择页面", ["持仓总览", "持仓明细", "关注股票", "实时行情"]
    )

    holdings_df = load_holdings()

    if holdings_df.empty:
        st.error("未找到持仓数据!")
        st.info(f"请确保文件存在: {HOLDING_FILE}")
        return

    if page == "持仓总览":
        show_overview(holdings_df)
    elif page == "持仓明细":
        show_holdings_detail(holdings_df)
    elif page == "关注股票":
        show_watchlist()
    elif page == "实时行情":
        show_realtime_quotes(holdings_df)


def show_overview(holdings_df):
    st.title("📈 持仓总览")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("总持仓数", len(holdings_df))
    with col2:
        a_count = len(holdings_df[holdings_df["市场"] == "A股"])
        st.metric("A股持仓", a_count)
    with col3:
        hk_count = len(holdings_df[holdings_df["市场"] == "港股"])
        st.metric("港股持仓", hk_count)
    with col4:
        us_count = len(holdings_df[holdings_df["市场"] == "美股"])
        st.metric("美股持仓", us_count)

    st.subheader("市场分布")
    market_counts = holdings_df["市场"].value_counts()
    fig = px.pie(
        values=market_counts.values,
        names=market_counts.index,
        title="持仓市场分布",
        hole=0.4,
    )
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("账户类型分布")
    col1, col2 = st.columns(2)
    with col1:
        account_counts = holdings_df["账户类型"].value_counts()
        st.bar_chart(account_counts)
    with col2:
        fig = px.pie(
            values=account_counts.values,
            names=account_counts.index,
            title="账户类型分布",
        )
        st.plotly_chart(fig, use_container_width=True)


def show_holdings_detail(holdings_df):
    st.title("📋 持仓明细")

    tabs = st.tabs(["全部", "A股", "港股", "美股"])

    for tab, market in zip(tabs, ["全部", "A股", "港股", "美股"]):
        with tab:
            if market == "全部":
                df = holdings_df
            else:
                df = holdings_df[holdings_df["市场"] == market]

            if df.empty:
                st.info(f"暂无{market}持仓")
            else:
                st.dataframe(
                    df[
                        [
                            "股票名称",
                            "代码",
                            "市场",
                            "持股数",
                            "成本价",
                            "货币",
                            "账户类型",
                        ]
                    ],
                    use_container_width=True,
                    hide_index=True,
                )

                if st.button(f"获取实时行情 - {market}", key=f"btn_{market}"):
                    codes = df["代码"].tolist()
                    with st.spinner("获取行情中..."):
                        prices = get_stock_prices(codes)

                    if prices:
                        result_df = df.copy()
                        result_df["实时价格"] = result_df["代码"].map(
                            lambda x: prices.get(x, {}).get("current", "-")
                        )
                        result_df["涨跌幅(%)"] = result_df["代码"].map(
                            lambda x: prices.get(x, {}).get("change_pct", "-")
                        )
                        st.dataframe(
                            result_df[
                                [
                                    "股票名称",
                                    "代码",
                                    "持股数",
                                    "成本价",
                                    "实时价格",
                                    "涨跌幅(%)",
                                ]
                            ],
                            use_container_width=True,
                            hide_index=True,
                        )


def show_watchlist():
    st.title("⭐ 关注股票")

    watchlist = parse_watchlist()

    tabs = st.tabs(["A股", "港股", "美股"])

    for tab, market in zip(tabs, ["A股", "港股", "美股"]):
        with tab:
            stocks = watchlist.get(market, [])
            if not stocks:
                st.info(f"暂无{market}关注股票")
            else:
                df = pd.DataFrame(stocks)
                st.dataframe(df, use_container_width=True, hide_index=True)

                if st.button(f"获取行情 - {market}", key=f"watch_btn_{market}"):
                    codes = [s["code"] for s in stocks]
                    with st.spinner("获取行情中..."):
                        quotes = get_realtime_quotes(codes)

                    if quotes:
                        result = []
                        for stock in stocks:
                            code = stock["code"]
                            if code in quotes:
                                q = quotes[code]
                                result.append(
                                    {
                                        "名称": stock["name"],
                                        "代码": code,
                                        "现价": q.get("今开", "-"),
                                        "涨跌幅": q.get("涨跌幅", "-"),
                                        "成交量": q.get("成交量", "-"),
                                    }
                                )
                        st.dataframe(
                            pd.DataFrame(result),
                            use_container_width=True,
                            hide_index=True,
                        )


def show_realtime_quotes(holdings_df):
    st.title("📊 实时行情")

    market = st.selectbox("选择市场", ["A股", "港股", "美股"])

    if market == "A股":
        codes = holdings_df[holdings_df["市场"] == "A股"]["代码"].tolist()
    elif market == "港股":
        codes = holdings_df[holdings_df["市场"] == "港股"]["代码"].tolist()
    else:
        codes = holdings_df[holdings_df["市场"] == "美股"]["代码"].tolist()

    if not codes:
        st.warning(f"暂无{market}持仓")
        return

    if st.button("刷新行情"):
        with st.spinner("获取中..."):
            quotes = get_realtime_quotes(codes)

        if quotes:
            for code, data in quotes.items():
                with st.expander(
                    f"**{code}** - {data.get('名称', '-')}", expanded=False
                ):
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("现价", data.get("今开", "-"))
                    with col2:
                        st.metric("涨跌幅", data.get("涨跌幅", "-"))
                    with col3:
                        st.metric("成交量", data.get("成交量", "-"))

                    st.write("**详细信息:**")
                    st.json(data)


if __name__ == "__main__":
    main()
