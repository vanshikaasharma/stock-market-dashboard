"""
Download stock data from Yahoo Finance and save one CSV with a Ticker column
plus Daily_Return, Cum_Return, Drawdown, and Rolling_Vol_21d for Power BI / Tableau.
"""

import pandas as pd
import yfinance as yf
from datetime import datetime, timedelta

TICKERS = ["AAPL", "MSFT", "TSLA", "NVDA", "^GSPC"]  # ^GSPC = S&P 500 index
YEARS_BACK = 5

end_date = datetime.now()
start_date = end_date - timedelta(days=365 * YEARS_BACK)

def col_name(c):
    name = c[0] if isinstance(c, tuple) else c
    return str(name).replace(" ", "_").strip()

all_data = []
for ticker in TICKERS:
    print(f"Downloading {ticker}...")
    try:
        data = yf.download(ticker, start=start_date, end=end_date, progress=False, auto_adjust=True)
        if data.empty:
            print(f"  No data for {ticker}, skipping.")
            continue
        data = data.reset_index()
        data.columns = [col_name(c) for c in data.columns]
        data["Ticker"] = ticker.replace("^", "")

        # Daily return
        data["Daily_Return"] = data["Close"].pct_change()

        # Cumulative return from first date (1 = 100%)
        first_close = data["Close"].iloc[0]
        data["Cum_Return"] = (data["Close"] / first_close) - 1.0

        # Drawdown from running max of Close
        data["Running_Max"] = data["Close"].cummax()
        data["Drawdown"] = (data["Close"] - data["Running_Max"]) / data["Running_Max"]
        data = data.drop(columns=["Running_Max"])

        # 21-day rolling volatility (annualized, ~252 trading days)
        data["Rolling_Vol_21d"] = data["Daily_Return"].rolling(21).std() * (252 ** 0.5)

        all_data.append(data)
    except Exception as e:
        print(f"  Error for {ticker}: {e}")

if not all_data:
    print("No data downloaded. Check ticker symbols and internet.")
    exit(1)

combined = pd.concat(all_data, ignore_index=True)
out_file = "stock_data.csv"
combined.to_csv(out_file, index=False)
print(f"\nDone! Saved {len(combined)} rows to '{out_file}'.")
print("Columns include: Date, Open, High, Low, Close, Volume, Ticker,")
print("  Daily_Return, Cum_Return, Drawdown, Rolling_Vol_21d.")
print("Import into Power BI or Tableau and use 'Ticker' for comparisons.")
