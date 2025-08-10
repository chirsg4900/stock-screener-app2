import streamlit as st
import yfinance as yf
import pandas as pd
import time
import io

@st.cache_data(show_spinner=False)
def load_sp500_tickers():
    url = 'https://en.wikipedia.org/wiki/List_of_S%26P_500_companies'
    tables = pd.read_html(url)
    sp500_table = tables[0]
    return sp500_table['Symbol'].tolist()

@st.cache_data(show_spinner=False)
def get_stock_data(ticker):
    try:
        ticker_obj = yf.Ticker(ticker)
        info = ticker_obj.info
        data = {
            "Ticker": ticker,
            "Price": info.get('currentPrice'),
            "Market Cap": info.get('marketCap'),
            "Enterprise Value": info.get('enterpriseValue'),
            "EBITDA": info.get('ebitda'),
            "Debt to Equity": info.get('debtToEquity'),
            "Trailing P/E": info.get('trailingPE'),
            "Forward P/E": info.get('forwardPE'),
            "Price to Book": info.get('priceToBook'),
            "Dividend Yield": info.get('dividendYield'),
            "Profit Margins": info.get('profitMargins'),
            "Return on Assets": info.get('returnOnAssets'),
            "Return on Equity": info.get('returnOnEquity'),
            "Quick Ratio": info.get('quickRatio'),
            "Beta": info.get('beta')
        }
        return data
    except Exception as e:
        return None

def to_excel(df):
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        df.to_excel(writer, index=False, sheet_name='Filtered Stocks')
        writer.save()
    processed_data = output.getvalue()
    return processed_data

def main():
    st.title("Enhanced Interactive S&P 500 Stock Screener")

    st.markdown("""
    This app lets you filter S&P 500 stocks based on many financial metrics.
    Data source: Yahoo Finance via yfinance Python package.
    """)

    tickers = load_sp500_tickers()

    st.sidebar.header("Filter Stocks")

    price_min, price_max = st.sidebar.slider("Price ($)", 0.0, 2000.0, (0.0, 500.0))
    market_cap_min = st.sidebar.number_input("Min Market Cap (Billion $)", 0.0, 5000.0, 10.0)
    debt_to_equity_max = st.sidebar.slider("Max Debt to Equity", 0.0, 5.0, 2.0)
    trailing_pe_max = st.sidebar.slider("Max Trailing P/E", 0.0, 100.0, 30.0)
    forward_pe_max = st.sidebar.slider("Max Forward P/E", 0.0, 100.0, 25.0)
    dividend_yield_min = st.sidebar.slider("Min Dividend Yield (%)", 0.0, 15.0, 0.0)
    profit_margin_min = st.sidebar.slider("Min Profit Margin (%)", -50.0, 50.0, 0.0)
    beta_max = st.sidebar.slider("Max Beta", 0.0, 5.0, 2.0)
    return_on_equity_min = st.sidebar.slider("Min Return on Equity (%)", -100.0, 100.0, 0.0)

    st.write("Fetching data for S&P 500 stocks... This can take a few minutes.")

    data_list = []
    progress_text = st.empty()

    for i, ticker in enumerate(tickers):
        progress_text.text(f"Fetching {i+1}/{len(tickers)}: {ticker}")
        data = get_stock_data(ticker)
        if data:
            data_list.append(data)
        time.sleep(0.3)

    progress_text.text("Fetching complete!")

    df = pd.DataFrame(data_list)

    # Convert decimal percentages to actual percent values
    for col in ['Dividend Yield', 'Profit Margins', 'Return on Assets', 'Return on Equity']:
        if col in df.columns:
            df[col] = df[col].apply(lambda x: x * 100 if pd.notnull(x) else x)

    df_clean = df.dropna(subset=['Price', 'Market Cap', 'Debt to Equity', 'Trailing P/E', 'Forward P/E', 'Dividend Yield', 'Profit Margins', 'Beta', 'Return on Equity'])

    filtered = df_clean[
        (df_clean['Price'] >= price_min) & (df_clean['Price'] <= price_max) &
        (df_clean['Market Cap'] >= market_cap_min * 1e9) &
        (df_clean['Debt to Equity'] <= debt_to_equity_max) &
        (df_clean['Trailing P/E'] <= trailing_pe_max) &
        (df_clean['Forward P/E'] <= forward_pe_max) &
        (df_clean['Dividend Yield'] >= dividend_yield_min) &
        (df_clean['Profit Margins'] >= profit_margin_min) &
        (df_clean['Beta'] <= beta_max) &
        (df_clean['Return on Equity'] >= return_on_equity_min)
    ]

    st.write(f"Found {len(filtered)} stocks matching your criteria.")
    st.dataframe(filtered.reset_index(drop=True))

    excel_data = to_excel(filtered)
    st.download_button(
        label="📥 Download filtered results as Excel",
        data=excel_data,
        file_name='filtered_stocks.xlsx',
        mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

if __name__ == "__main__":
    main()
