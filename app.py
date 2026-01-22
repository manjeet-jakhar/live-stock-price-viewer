import streamlit as st
import yfinance as yf
import pandas as pd

st.set_page_config(page_title="Stock Viewer", layout="wide")

st.title("📈 Live Stock Price Viewer with Table & Graph")
st.write("Search any stock and view its data in table and graph")

stock = st.text_input("Enter Stock Symbol (AAPL, TSLA, TCS.NS, RELIANCE.NS)", "TCS.NS")
period = st.selectbox("Select Time Period", ["1mo", "3mo", "6mo", "1y", "5y", "max"])

if st.button("Search Stock"):

    try:
        ticker = yf.Ticker(stock)
        data = ticker.history(period=period)

        # 🔴 CRITICAL CHECK
        if data is None or data.empty:
            st.error("❌ No data found. Please check the stock symbol or try another period.")
            st.stop()

        # Reset index
        data = data.reset_index()

        # Ensure required columns exist
        if "Close" not in data.columns or "Volume" not in data.columns:
            st.error("⚠️ Required data columns not found.")
            st.stop()

        # Convert to numeric safely
        data["Close"] = pd.to_numeric(data["Close"], errors="coerce")
        data["Volume"] = pd.to_numeric(data["Volume"], errors="coerce")

        data.dropna(inplace=True)

        # After cleaning, recheck
        if data.empty:
            st.error("⚠️ Data became empty after cleaning.")
            st.stop()

        # ---------------------------
        # Latest Price
        # ---------------------------
        latest_price = round(float(data["Close"].iloc[-1]), 2)
        st.metric("💰 Current Price", latest_price)

        # ---------------------------
        # Layout
        # ---------------------------
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("📋 Stock Data Table")
            st.dataframe(data.tail(20), use_container_width=True)

        with col2:
            st.subheader("📉 Closing Price Trend")
            st.line_chart(data.set_index("Date")["Close"])

        # ---------------------------
        # Volume Graph
        # ---------------------------
        st.subheader("📊 Trading Volume")
        st.bar_chart(data.set_index("Date")["Volume"])

    except Exception as e:
        st.error("⚠️ Unexpected error occurred")
        st.code(str(e))
