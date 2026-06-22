# extract_news.py
# This file pulls news headlines from Finnhub API

import requests
import pandas as pd
import sys
import os
import time
from datetime import datetime, timedelta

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

def get_news(symbol):
    """
    This function asks Finnhub for news headlines
    for one company at a time
    """
    print(f"📰 Fetching news for {COMPANIES[symbol]}...")

    # Get news from last 30 days
    today = datetime.today().strftime("%Y-%m-%d")
    month_ago = (datetime.today() - timedelta(days=30)).strftime("%Y-%m-%d")

    # Build the URL
    url = "https://finnhub.io/api/v1/company-news"

    # Parameters we send with our request
    params = {
        "symbol": symbol,        # which company
        "from": month_ago,       # start date
        "to": today,             # end date
        "token": config.FINNHUB_KEY  # our ID badge
    }

    # Send the request to Finnhub
    response = requests.get(url, params=params)

    # Check if it worked
    if response.status_code == 200:
        data = response.json()

        # Check if we got any news
        if len(data) == 0:
            print(f" No news found for {symbol}")
            return None

        # Convert to a clean table using pandas
        df = pd.DataFrame(data)

        # Keep only the columns we need
        df = df[["datetime", "headline", "source", "url"]]

        # Convert timestamp to readable date
        df["date"] = pd.to_datetime(df["datetime"], unit="s").dt.strftime("%Y-%m-%d")

        # Add company symbol
        df["symbol"] = symbol
        df["company"] = COMPANIES[symbol]

        # Drop the old datetime column
        df = df.drop(columns=["datetime"])

        print(f" Got {len(df)} news articles for {COMPANIES[symbol]}!")
        return df

    else:
        print(f" Request failed: {response.status_code}")
        return None


def get_all_news():
    """
    This function loops through all 5 companies
    and combines all their news into one big table
    """
    all_news = []

    for symbol in COMPANIES:
        df = get_news(symbol)
        if df is not None:
            all_news.append(df)
        time.sleep(1)  # wait 1 second between requests

    # Combine all companies into one table
    final_df = pd.concat(all_news, ignore_index=True)
    print(f"\n Total news articles collected: {len(final_df)}")
    return final_df


# Test it
if __name__ == "__main__":
    data = get_all_news()
    print("\n📰 Sample of your news data:")
    print(data.head(10))