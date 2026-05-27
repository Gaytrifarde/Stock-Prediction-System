import yfinance as yf
import pandas as pd

def fetch_and_analyze_stock(symbol):
    # Ensure it appends the Indian NSE extension if not typed
    if ".NS" not in symbol.upper():
        symbol = symbol.upper() + ".NS"
    else:
        symbol = symbol.upper()

    # Download 6 months of historical data
    data = yf.download(
        symbol,
        period="6mo",
        interval="1d",
        auto_adjust=True
    )

    if data.empty:
        return None, None, None

    # Handle MultiIndex columns if thrown by yfinance
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)

    # Flatten series to ensure rolling calculations operate smoothly
    close_price = data["Close"].squeeze()

    # Calculate Moving Averages
    data["SMA_50"] = close_price.rolling(window=50).mean()
    data["EMA_20"] = close_price.ewm(span=20, adjust=False).mean()

    # Get values for signal processing
    latest_close = float(close_price.iloc[-1])
    latest_ema = float(data["EMA_20"].iloc[-1])
    latest_sma = float(data["SMA_50"].iloc[-1])
    
    prev_ema = float(data["EMA_20"].iloc[-2])
    prev_sma = float(data["SMA_50"].iloc[-2])

    # Execute original signal matrix rules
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

