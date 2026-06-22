# extract_stocks.py
# This file pulls daily stock prices from Alpha Vantage API

import requests
import pandas as pd
import sys
import os
import time

# This lets us import config.py from the parent folder
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

# The 5 companies we want to track
COMPANIES = {
    "AAPL": "Apple",
    "TSLA": "Tesla",
    "MSFT": "Microsoft",
    "NVDA": "NVIDIA",
    "AMZN": "Amazon"
}

def get_stock_data(symbol):
    """
    This function asks Alpha Vantage for stock prices
    for one company at a time
    """
    print(f" Fetching stock data for {COMPANIES[symbol]}...")

    # Build the URL — like typing an address into a browser
    url = "https://www.alphavantage.co/query"

    # These are the parameters we send with our request
    params = {
        "function": "TIME_SERIES_DAILY",  # we want daily prices
        "symbol": symbol,                  # which company
        "apikey": config.ALPHA_VANTAGE_KEY, # our ID badge
        "outputsize": "compact"            # last 100 days only
    }

    # Send the request to Alpha Vantage
    response = requests.get(url, params=params)

    # Check if it worked
    if response.status_code == 200:
        data = response.json()

        # Check if we got actual stock data back
        if "Time Series (Daily)" not in data:
            print(f" No data for {symbol}. Response: {data}")
            return None

        # Get the daily prices
        daily_data = data["Time Series (Daily)"]

        # Convert to a clean table using pandas
        df = pd.DataFrame.from_dict(daily_data, orient="index")

        # Rename columns to readable names
        df.columns = ["open", "high", "low", "close", "volume"]

        # Add extra columns
        df["symbol"] = symbol
        df["company"] = COMPANIES[symbol]
        df["date"] = df.index

        # Convert numbers from text to actual numbers
        df["open"]   = df["open"].astype(float)
        df["high"]   = df["high"].astype(float)
        df["low"]    = df["low"].astype(float)
        df["close"]  = df["close"].astype(float)
        df["volume"] = df["volume"].astype(int)

        # Calculate daily price change %
        # Example: if open was 100 and close is 105 → change is +5%
        df["price_change_pct"] = ((df["close"] - df["open"]) / df["open"] * 100).round(2)

        # Reset the index
        df = df.reset_index(drop=True)

        print(f" Got {len(df)} days of data for {COMPANIES[symbol]}!")
        return df

    else:
        print(f" Request failed: {response.status_code}")
        return None


def get_all_stocks():
    """
    This function loops through all 5 companies
    and combines all their data into one big table.
    Falls back to cached data if the API rate limit is hit.
    """
    cache_path = os.path.join(os.path.dirname(__file__), "..", "data_cache", "stocks_cache.csv")
    all_data = []

    for symbol in COMPANIES:
        df = get_stock_data(symbol)
        if df is not None:
            all_data.append(df)
        time.sleep(15)

    if len(all_data) == 0:
        print("API limit hit — loading cached data instead")
        if os.path.exists(cache_path):
            final_df = pd.read_csv(cache_path)
            print(f" Loaded {len(final_df)} cached rows")
            return final_df
        else:
            raise Exception("No cached data available and API failed completely")

    final_df = pd.concat(all_data, ignore_index=True)

    # Save a fresh cache every time it succeeds
    os.makedirs(os.path.dirname(cache_path), exist_ok=True)
    final_df.to_csv(cache_path, index=False)

    print(f"\n Total rows collected: {len(final_df)}")
    return final_df

    # Test it
if __name__ == "__main__":
    data = get_all_stocks()
    print("\n📊 Sample of your data:")
    print(data.head(10))