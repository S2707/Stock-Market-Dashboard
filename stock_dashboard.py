import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objs as go
from datetime import date, timedelta

# --- Configuration ---
START_DATE = "2020-01-01"
TODAY = date.today().strftime("%Y-%m-%d")

# --- App Layout & Title ---
st.set_page_config(page_title="Market Eye", layout="wide")
st.title("📈 Real-Time Stock Market Dashboard")

# --- Sidebar ---
st.sidebar.header("User Input")
ticker = st.sidebar.text_input("Enter Stock Ticker (e.g., AAPL, GOOGL, TSLA):", "AAPL")

# Date Range Selection
start_date = st.sidebar.date_input("Start Date", date.today() - timedelta(days=365))
end_date = st.sidebar.date_input("End Date", date.today())

# --- Functions ---
@st.cache_data
def load_data(ticker, start, end):
    """Fetches stock data from Yahoo Finance."""
    try:
        data = yf.download(ticker, start=start, end=end)
        data.reset_index(inplace=True)
        return data
    except Exception as e:
        return None

# --- Main Execution ---
data_load_state = st.text("Loading data...")
data = load_data(ticker, start_date, end_date)
data_load_state.text("Loading data... Done!")

if data is not None and not data.empty:
    # 1. Display Raw Data
    st.subheader(f"Raw Data for {ticker.upper()}")
    st.dataframe(data.tail())

    # 2. Interactive Time Series Plot
    st.subheader("Price History")
    
    # Calculate Simple Moving Average (SMA)
    data['SMA_50'] = data['Close'].rolling(window=50).mean()

    fig = go.Figure()
    
    # Candlestick Chart
    fig.add_trace(go.Candlestick(
        x=data['Date'],
        open=data['Open'],
        high=data['High'],
        low=data['Low'],
        close=data['Close'],
        name='Market Data'
    ))

    # Add SMA line
    fig.add_trace(go.Scatter(
        x=data['Date'], 
        y=data['SMA_50'], 
        line=dict(color='orange', width=2), 
        name='50-Day SMA'
    ))

    fig.update_layout(
        title=f'{ticker.upper()} Share Price',
        yaxis_title='Stock Price (USD)',
        xaxis_rangeslider_visible=False,
        template="plotly_dark"
    )
    
    st.plotly_chart(fig, use_container_width=True)

   # 3. Key Metrics
    # We use float() to ensure all values are simple numbers
    current_price = float(data['Close'].iloc[-1])
    prev_price = float(data['Close'].iloc[-2])
    delta = current_price - prev_price
    
    period_high = float(data['High'].max())
    period_low = float(data['Low'].min())
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Current Price", f"${current_price:.2f}", f"{delta:.2f}")
    col2.metric("High (Period)", f"${period_high:.2f}")
    col3.metric("Low (Period)", f"${period_low:.2f}")

else:
    st.error("No data found! Please check the Ticker Symbol.")

# --- Footer ---
st.markdown("---")
st.markdown("built with Python & Streamlit")