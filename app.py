import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import time

# --- Page Configuration & Theme ---
st.set_page_config(
    page_title="StockVision - AI Stock Analyzer",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Sidebar Theme Toggle
theme_mode = st.sidebar.radio("Theme Mode", ["Dark", "Light"], index=0, horizontal=True)
primary_color = "#00d4ff" if theme_mode == "Dark" else "#007bff"
bg_color = "#0e1117" if theme_mode == "Dark" else "#f8f9fa"
card_bg = "#1e2130" if theme_mode == "Dark" else "#ffffff"
text_color = "#ffffff" if theme_mode == "Dark" else "#000000"

# Custom CSS
st.markdown(f"""
    <style>
    .stApp {{
        background-color: {bg_color};
        color: {text_color};
    }}
    .stMetric {{
        background-color: {card_bg};
        padding: 20px;
        border-radius: 12px;
        border: 1px solid {primary_color}33;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }}
    .news-card {{
        background-color: {card_bg};
        padding: 15px;
        border-radius: 10px;
        margin-bottom: 10px;
        border-left: 5px solid {primary_color};
        transition: transform 0.2s;
    }}
    .news-card:hover {{
        transform: translateX(5px);
    }}
    .sector-badge {{
        background-color: {primary_color}22;
        padding: 4px 12px;
        border-radius: 15px;
        font-size: 0.8rem;
        color: {primary_color};
        border: 1px solid {primary_color};
    }}
    .sidebar-footer {{
        position: fixed;
        bottom: 10px;
        width: 260px;
        font-size: 0.7rem;
        color: #888;
        padding: 10px;
        border-top: 1px solid #333;
    }}
    </style>
""", unsafe_allow_html=True)

# --- State Management ---
if 'portfolio' not in st.session_state:
    st.session_state.portfolio = []

# --- Data Fetching ---

@st.cache_data(ttl=300)
def get_historical_data(ticker, start, end):
    try:
        data = yf.download(ticker, start=start, end=end, progress=False)
        if not data.empty:
            if isinstance(data.columns, pd.MultiIndex):
                data.columns = data.columns.get_level_values(0)
        return data
    except Exception as e:
        st.error(f"Error fetching history for {ticker}: {e}")
        return pd.DataFrame()

@st.cache_resource(ttl=3600) # Increase cache to 1 hour for stability
def get_stock_info(ticker):
    max_retries = 3
    for attempt in range(max_retries):
        try:
            stock = yf.Ticker(ticker)
            # Accessing a property to trigger the actual fetch
            _ = stock.info 
            return stock.info, stock
        except Exception as e:
            if attempt < max_retries - 1:
                time.sleep(1) # Wait before retry
                continue
            st.error(f"Network Timeout/Error fetching info for {ticker}. Please check your connection.")
            return {}, None

@st.cache_data(ttl=3600)
def get_comparison_data(tickers, start, end):
    try:
        data = yf.download(tickers, start=start, end=end, progress=False)['Close']
        if isinstance(data, pd.Series): data = data.to_frame()
        return data
    except Exception:
        return pd.DataFrame()

# --- Helper Functions ---

def format_number(num):
    if num is None: return "N/A"
    if abs(num) >= 1e12: return f"{num/1e12:.2f}T"
    if abs(num) >= 1e9: return f"{num/1e9:.2f}B"
    if abs(num) >= 1e6: return f"{num/1e6:.2f}M"
    return f"{num:,.2f}"

def get_relative_time(timestamp):
    delta = datetime.now() - datetime.fromtimestamp(timestamp)
    if delta.days > 0: return f"{delta.days}d ago"
    hours = delta.seconds // 3600
    if hours > 0: return f"{hours}h ago"
    minutes = delta.seconds // 60
    return f"{minutes}m ago"

# --- Visualization Module ---

def render_main_chart(df, chart_type, indicators):
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.05, row_heights=[0.7, 0.3])
    
    if chart_type == "Line":
        fig.add_trace(go.Scatter(x=df.index, y=df['Close'], name='Close', line=dict(color=primary_color, width=2)), row=1, col=1)
    else: # Candlestick
        fig.add_trace(go.Candlestick(x=df.index, open=df['Open'], high=df['High'], low=df['Low'], close=df['Close'], name='OHLC'), row=1, col=1)

    # Indicators logic (Simplified for space)
    if 'SMA 20' in indicators: fig.add_trace(go.Scatter(x=df.index, y=df['Close'].rolling(20).mean(), name='SMA 20'), row=1, col=1)
    if 'Bollinger Bands' in indicators:
        sma = df['Close'].rolling(20).mean()
        std = df['Close'].rolling(20).std()
        fig.add_trace(go.Scatter(x=df.index, y=sma+2*std, name='Upper BB', line=dict(width=0), showlegend=False), row=1, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=sma-2*std, name='Lower BB', fill='tonexty'), row=1, col=1)

    colors = ['#26a69a' if c >= o else '#ef5350' for o, c in zip(df['Open'], df['Close'])]
    fig.add_trace(go.Bar(x=df.index, y=df['Volume'], name='Volume', marker_color=colors), row=2, col=1)

    fig.update_layout(template="plotly_dark" if theme_mode == "Dark" else "plotly_white", height=600, margin=dict(l=0, r=0, t=30, b=0), xaxis_rangeslider_visible=False)
    return fig

# --- App Layout ---

st.sidebar.title("📈 StockVision")
ticker_symbol = st.sidebar.text_input("Analysis Ticker", value="AAPL").upper()

menu = st.sidebar.selectbox("Navigation", ["Market Dashboard", "Portfolio Tracker", "Stock Comparison"])

st.sidebar.markdown(f"""
    <div class="sidebar-footer">
        Data: Yahoo Finance (yfinance)<br>
        Build: StockVision v2.0<br>
        © 2026 AI Financial Labs
    </div>
""", unsafe_allow_html=True)

# --- Market Dashboard ---
if menu == "Market Dashboard":
    if ticker_symbol:
        with st.spinner(f"Loading {ticker_symbol}..."):
            info, stock_obj = get_stock_info(ticker_symbol)
            hist = get_historical_data(ticker_symbol, datetime.now()-timedelta(days=365), datetime.now())

        if not hist.empty:
            # Header
            st.markdown(f"## {info.get('longName', ticker_symbol)} <span class='sector-badge'>{info.get('sector', 'N/A')}</span>", unsafe_allow_html=True)
            
            # Metrics
            m1, m2, m3, m4 = st.columns(4)
            lp, pp = float(hist['Close'].iloc[-1]), float(hist['Close'].iloc[-2])
            m1.metric("Current Price", f"${lp:,.2f}", f"{lp-pp:+.2f} ({(lp-pp)/pp*100:+.2f}%)")
            m2.metric("Market Cap", format_number(info.get('marketCap')))
            m3.metric("52W High", f"${info.get('fiftyTwoWeekHigh', 0):,.2f}")
            m4.metric("Avg Volume", format_number(info.get('averageVolume')))

            # Main Chart & Analysis
            tab_chart, tab_info, tab_news = st.tabs(["📊 Interactive Chart", "🏢 Fundamentals", "📰 Latest News"])
            
            with tab_chart:
                c_type = st.radio("Chart Type", ["Candlestick", "Line"], horizontal=True)
                inds = st.multiselect("Indicators", ["SMA 20", "Bollinger Bands"])
                st.plotly_chart(render_main_chart(hist, c_type, inds), use_container_width=True)

            with tab_info:
                col_f1, col_f2 = st.columns(2)
                                with col_f1:
                    st.write("**Recent Financials**")
                    try:
                        if stock_obj is not None:
                            fins = stock_obj.financials
                            if hasattr(fins, 'head') and not fins.empty:
                                st.dataframe(fins.head(5), use_container_width=True)
                            else:
                                st.info("Financial data not available for this ticker.")
                        else:
                            st.info("Stock information could not be loaded.")
                    except Exception:
                        st.info("Financial data not available for this ticker.")
                with col_f2:
                    st.write("**Company Profile**")
                    st.write(info.get('longBusinessSummary', 'N/A')[:500] + "...")

            with tab_news:
                st.markdown("### Top Stories")
                news = stock_obj.news if stock_obj is not None else []


                with col_f2:
                    st.write("**Company Profile**")
                    st.write(info.get('longBusinessSummary', 'N/A')[:500] + "...")

            with tab_news:
                st.markdown("### Top Stories")
                news = stock_obj.news
                valid_news_count = 0
                if news:
                    for item in news:
                        title = item.get('title')
                        link = item.get('link')
                        if not title or not link: # Skip incomplete items
                            continue
                        
                        publisher = item.get('publisher', 'Unknown Publisher')
                        publish_time = item.get('providerPublishTime', 0)
                        
                        st.markdown(f"""
                        <div class="news-card">
                            <h4 style="margin:0; color:{primary_color};">
                                <a href="{link}" target="_blank" style="text-decoration:none; color:inherit;">{title}</a>
                            </h4>
                            <p style="margin:5px 0 0 0; font-size:0.8rem; opacity:0.8;">
                                {publisher} • {get_relative_time(publish_time) if publish_time else "N/A"}
                            </p>
                        </div>
                        """, unsafe_allow_html=True)
                        valid_news_count += 1
                        if valid_news_count >= 10: break
                
                if valid_news_count == 0:
                    st.info("No valid news stories found for this ticker at the moment.")

# --- Portfolio Tracker ---
elif menu == "Portfolio Tracker":
    st.markdown("# 💼 Portfolio Tracker")
    
    with st.expander("➕ Add New Holding"):
        with st.form("add_holding"):
            p_tick = st.text_input("Ticker").upper()
            p_shares = st.number_input("Shares", min_value=0.1)
            p_price = st.number_input("Buy Price", min_value=0.01)
            if st.form_submit_button("Add to Portfolio"):
                st.session_state.portfolio.append({'ticker': p_tick, 'shares': p_shares, 'buy_price': p_price})
                st.success(f"Added {p_tick} to portfolio!")

    if st.session_state.portfolio:
        p_data = []
        for h in st.session_state.portfolio:
            inf, _ = get_stock_info(h['ticker'])
            cur_p = inf.get('currentPrice', h['buy_price'])
            val = cur_p * h['shares']
            cost = h['buy_price'] * h['shares']
            gain = val - cost
            p_data.append({
                'Ticker': h['ticker'], 'Shares': h['shares'], 'Buy Price': h['buy_price'],
                'Current Price': cur_p, 'Total Value': val, 'Gain/Loss': gain, '% Change': (gain/cost)*100
            })
        
        df_p = pd.DataFrame(p_data)
        
        # Summary Metrics
        sc1, sc2, sc3 = st.columns(3)
        total_val = df_p['Total Value'].sum()
        total_gain = df_p['Gain/Loss'].sum()
        sc1.metric("Total Portfolio Value", f"${total_val:,.2f}")
        sc2.metric("Total Gain/Loss", f"${total_gain:,.2f}", f"{(total_gain/(total_val-total_gain))*100:+.2f}%")
        
        # Charts
        col_pc1, col_pc2 = st.columns([2, 1])
        with col_pc1:
            st.dataframe(df_p.style.format({'Buy Price': '${:.2f}', 'Current Price': '${:.2f}', 'Total Value': '${:.2f}', 'Gain/Loss': '${:.2f}', '% Change': '{:.2f}%'}), use_container_width=True)
        with col_pc2:
            fig_pie = px.pie(df_p, values='Total Value', names='Ticker', hole=0.5, title="Allocation")
            fig_pie.update_layout(template="plotly_dark" if theme_mode == "Dark" else "plotly_white", margin=dict(t=30, b=0, l=0, r=0))
            st.plotly_chart(fig_pie, use_container_width=True)
            
        if st.button("Clear Portfolio"):
            st.session_state.portfolio = []
            st.rerun()
    else:
        st.info("Your portfolio is empty. Add your first holding above!")

# --- Stock Comparison ---
elif menu == "Stock Comparison":
    st.markdown("# ⚖️ Stock Comparison")
    c_ticks = st.multiselect("Select Tickers", ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA", "BTC-USD"], default=["AAPL", "MSFT"])
    if c_ticks:
        comp_df = get_comparison_data(c_ticks, datetime.now()-timedelta(days=365), datetime.now())
        if not comp_df.empty:
            norm_df = comp_df.div(comp_df.iloc[0]).mul(100)
            fig_comp = px.line(norm_df, title="Performance Comparison (Normalized to 100)")
            fig_comp.update_layout(template="plotly_dark" if theme_mode == "Dark" else "plotly_white")
            st.plotly_chart(fig_comp, use_container_width=True)
            st.dataframe(comp_df.describe(), use_container_width=True)
