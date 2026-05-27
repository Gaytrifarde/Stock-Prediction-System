import streamlit as st
import plotly.express as px
from stock_engine import fetch_and_analyze_stock

# Set up browser page options
st.set_page_config(
    page_title="Indian Stock Analyzer AI",
    page_icon="📈",
    layout="wide"
)

# Sidebar UI Controls
st.sidebar.title("📈 Indian Stock AI")
st.sidebar.write("Generate interactive charts, view statistics, and run technical crossover signals.")

# Search input box
stock_input = st.sidebar.text_input("Enter Indian Stock Symbol (e.g., TCS, RELIANCE, INFY)", value="TCS")

if stock_input:
    with st.spinner(f"Downloading live market data for {stock_input.upper()}..."):
        data, close_price, metrics = fetch_and_analyze_stock(stock_input)

    if data is None:
        st.error("Invalid Stock Symbol. Please verify the ticker prefix matches NSE listings.")
    else:
        st.sidebar.success(f"Connected to live market feed for {metrics['symbol']}!")

        # Create systematic tabs similar to your professor's layout
        tabs = st.tabs([
            "📊 Dashboard & Signals", 
            "🔍 Historical Dataset", 
            "📋 Statistical Summary"
        ])

        # TAB 1: Main Dashboard UI
        with tabs[0]:
            st.header(f"Live Dashboard: {metrics['symbol']}")
            
            # Show summary cards at the top
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Current Market Price", f"₹{metrics['latest_close']}")
            col2.metric("20 Day EMA Value", f"₹{metrics['latest_ema']}")
            col3.metric("50 Day SMA Value", f"₹{metrics['latest_sma']}")
            
            # Highlight target signal block with custom colors
            if "BUY" in metrics['signal']:
                col4.success(f"SIGNAL: {metrics['signal']}")
            elif "SELL" in metrics['signal']:
                col4.error(f"SIGNAL: {metrics['signal']}")
            else:
                col4.info(f"SIGNAL: {metrics['signal']}")

            st.subheader("Interactive Technical Chart")
            st.write("Use your mouse wheel to zoom in/out, or drag a selection box over the graph to isolate timelines.")

            # Create an interactive chart using Plotly instead of static Matplotlib
            fig = px.line(data, x=data.index, y="Close", title=f"{metrics['symbol']} Price Tracker")
            fig.add_scatter(x=data.index, y=data["SMA_50"], name="50 SMA", line=dict(dash='dash'))
            fig.add_scatter(x=data.index, y=data["EMA_20"], name="20 EMA")
            
            fig.update_layout(
                xaxis_title="Timeline Date",
                yaxis_title="Stock Price (INR ₹)",
                legend_title="Indicators",
                hovermode="x unified"
            )
            st.plotly_chart(fig, use_container_width=True)

        # TAB 2: Dataset Viewer & File Exporters
        with tabs[1]:
            st.header("Recent Session Logs")
            st.write("Below is the recorded closing data. You can sort columns or download the file as a raw CSV structure.")
            
            # Display interactive dataframe
            st.dataframe(data[["Open", "High", "Low", "Close", "Volume"]].tail(20), use_container_width=True)

            # Exporter function to let users download file content locally
            csv_data = data.to_csv().encode('utf-8')
            st.download_button(
                label="📥 Download Dataset as CSV",
                data=csv_data,
                file_name=f"{metrics['symbol']}_historical_data.csv",
                mime="text/csv"
            )

        # TAB 3: Basic Statistics Descriptive Matrix
        with tabs[2]:
            st.header("Technical Descriptive Framework")
            st.write("Automated numerical descriptions containing standard deviation fields, variance percentiles, and market volume data:")
            st.dataframe(data.describe(), use_container_width=True)
