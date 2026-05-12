# stock_analysi# 📈 StockVision - AI-Powered Financial Intelligence Dashboard

StockVision is a professional-grade stock market analysis and portfolio tracking application built with **Streamlit**, **yfinance**, and **Plotly**. It provides real-time market data, advanced technical charting, and deep financial insights in a sleek, user-friendly interface.

## ✨ Features

### 🔍 Market Analysis
- **Real-time Data**: Fetch live stock prices, market cap, P/E ratios, and volume.
- **Interactive Charts**: Switch between Candlestick, Line, and OHLC charts with zoom and pan capabilities.
- **Technical Indicators**: Overlay SMA 20, SMA 50, EMA 20, and Bollinger Bands.
- **Volume Analysis**: Integrated volume bar charts color-coded by price action.

### 💼 Portfolio Management
- **Live Tracking**: Add your holdings (ticker, shares, buy price) and track real-time gains/losses.
- **Allocation Insights**: View your portfolio distribution with an interactive donut chart.
- **Persistent State**: Your portfolio stays active throughout your session.

### ⚖️ Stock Comparison
- **Normalized Performance**: Compare up to 5 tickers on a single chart, normalized to 100 for true performance benchmarking.
- **Statistical Summary**: Quick comparison of volatility and price ranges.

### 📰 Deep Insights
- **Financial Statements**: Access recent Income Statements and Balance Sheets.
- **Analyst Ratings**: View recent professional recommendations and price targets.
- **Earnings History**: Grouped bar charts showing Actual vs. Estimated EPS.
- **News Feed**: Stay updated with the latest headlines, publisher info, and relative timestamps.

### 🎨 Premium UI/UX
- **Theme Toggle**: Switch between **Dark** and **Light** modes instantly.
- **Responsive Design**: Custom CSS for styled metrics, news cards, and badges.
- **Robust Error Handling**: Automatic retries for network timeouts and defensive data fetching.

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- Pip (Python package manager)

### Installation
1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/stockvision.git
   cd stockvision
   ```

2. Install the required dependencies:
   ```bash
   pip install streamlit yfinance pandas plotly
   ```

### Running the App
Execute the following command in your terminal:
```bash
streamlit run app.py
```

## 🛠️ Technology Stack
- **Frontend**: [Streamlit](https://streamlit.io/)
- **Data Source**: [yfinance](https://github.com/ranaroussi/yfinance) (Yahoo Finance API)
- **Charts**: [Plotly Graph Objects](https://plotly.com/python/)
- **Data Processing**: [Pandas](https://pandas.pydata.org/)

## 📜 License
This project is licensed under the MIT License - see the LICENSE file for details.

---
Built with ❤️ for investors and data enthusiasts.s
