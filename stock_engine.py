import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go


# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="Stock Analysis Dashboard",
    page_icon="📈",
    layout="wide"
)


# ---------------- FUNCTION ----------------

def fetch_and_analyze_stock(symbol):

    # Add NSE extension
    if ".NS" not in symbol.upper():
        symbol = symbol.upper() + ".NS"
    else:
        symbol = symbol.upper()

    # Download 6 months data
    data = yf.download(
        symbol,
        period="6mo",
        interval="1d",
        auto_adjust=True,
        progress=False
    )

    if data.empty:
        return None, None, None

    # Handle MultiIndex
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)

    # Get Close price
    close_price = data["Close"].squeeze()

    # Moving averages
    data["SMA_50"] = close_price.rolling(window=50).mean()
    data["EMA_20"] = close_price.ewm(
        span=20,
        adjust=False
    ).mean()

    # Remove rows where SMA is not available
    valid_data = data.dropna(subset=["SMA_50", "EMA_20"])

    if len(valid_data) < 2:
        return None, None, None

    # Latest values
    latest_close = float(close_price.iloc[-1])
    latest_ema = float(data["EMA_20"].iloc[-1])
    latest_sma = float(data["SMA_50"].iloc[-1])

    prev_ema = float(data["EMA_20"].iloc[-2])
    prev_sma = float(data["SMA_50"].iloc[-2])

    # Signal logic
    if prev_ema < prev_sma and latest_ema > latest_sma:

        signal = "STRONG BUY 🚀"
        color = "green"

    elif prev_ema > prev_sma and latest_ema < latest_sma:

        signal = "STRONG SELL 🚨"
        color = "red"

    elif latest_ema > latest_sma:

        signal = "BUY TREND 📈"
        color = "lightgreen"

    elif latest_ema < latest_sma:

        signal = "SELL TREND 📉"
        color = "orange"

    else:

        signal = "HOLD 😐"
        color = "gray"

    metrics = {
        "symbol": symbol,
        "latest_close": round(latest_close, 2),
        "latest_ema": round(latest_ema, 2),
        "latest_sma": round(latest_sma, 2),
        "signal": signal,
        "color": color
    }

    return data, close_price, metrics


# ---------------- TITLE ----------------

st.title("📈 Stock Analysis Dashboard")

st.write(
    "Analyze NSE stocks using 20-day EMA and 50-day SMA."
)

st.markdown("---")


# ---------------- SIDEBAR ----------------

st.sidebar.header("🔍 Stock Selection")

symbol = st.sidebar.text_input(
    "Enter NSE Stock Symbol",
    value="RELIANCE"
)

analyze = st.sidebar.button("Analyze Stock")


# ---------------- ANALYSIS ----------------

if analyze:

    with st.spinner("Downloading stock data..."):

        data, close_price, metrics = fetch_and_analyze_stock(symbol)

    # Check data
    if data is None:

        st.error(
            "Unable to download data. Please check the stock symbol."
        )

        st.stop()

    # ---------------- KPIs ----------------

    st.subheader(
        f"📊 {metrics['symbol']} Analysis"
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Current Price",
        f"₹{metrics['latest_close']}"
    )

    col2.metric(
        "20-Day EMA",
        f"₹{metrics['latest_ema']}"
    )

    col3.metric(
        "50-Day SMA",
        f"₹{metrics['latest_sma']}"
    )

    col4.metric(
        "Signal",
        metrics["signal"]
    )

    st.markdown("---")


    # ---------------- PRICE CHART ----------------

    st.subheader("📈 Price & Moving Averages")

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=data.index,
            y=close_price,
            name="Close Price",
            mode="lines"
        )
    )

    fig.add_trace(
        go.Scatter(
            x=data.index,
            y=data["EMA_20"],
            name="EMA 20",
            mode="lines"
        )
    )

    fig.add_trace(
        go.Scatter(
            x=data.index,
            y=data["SMA_50"],
            name="SMA 50",
            mode="lines"
        )
    )

    fig.update_layout(
        height=550,
        xaxis_title="Date",
        yaxis_title="Price",
        hovermode="x unified"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


    # ---------------- SIGNAL ----------------

    st.subheader("🎯 Trading Signal")

    if "STRONG BUY" in metrics["signal"]:

        st.success(
            f"Signal: {metrics['signal']}"
        )

    elif "STRONG SELL" in metrics["signal"]:

        st.error(
            f"Signal: {metrics['signal']}"
        )

    elif "BUY" in metrics["signal"]:

        st.info(
            f"Signal: {metrics['signal']}"
        )

    elif "SELL" in metrics["signal"]:

        st.warning(
            f"Signal: {metrics['signal']}"
        )

    else:

        st.write(
            f"Signal: {metrics['signal']}"
        )


    # ---------------- DATA TABLE ----------------

    st.subheader("📋 Recent Stock Data")

    display_data = data[
        ["Close", "EMA_20", "SMA_50"]
    ].tail(10)

    st.dataframe(
        display_data,
        use_container_width=True
    )

else:

    st.info(
        "👈 Enter a stock symbol in the sidebar and click **Analyze Stock**."
    )
