# transform.py
# This file cleans our data and runs sentiment analysis on news headlines

import pandas as pd
from textblob import TextBlob
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import our extract functions
from extract.extract_stocks import get_all_stocks
from extract.extract_news import get_all_news


def clean_stocks(df):
    """
    Cleans the stock price data
    """
    print(" Cleaning stock data...")

    # Remove duplicate rows
    df = df.drop_duplicates()

    # Remove rows with missing values
    df = df.dropna()

    # Make sure date is in correct format
    df["date"] = pd.to_datetime(df["date"])

    # Sort by date and symbol
    df = df.sort_values(["symbol", "date"], ascending=[True, False])

    # Reset index
    df = df.reset_index(drop=True)

    print(f" Stock data cleaned! {len(df)} rows remaining")
    return df


def clean_news(df):
    """
    Cleans the news data
    """
    print("🧹 Cleaning news data...")

    # Remove duplicate headlines
    df = df.drop_duplicates(subset=["headline"])

    # Remove rows with missing headlines
    df = df.dropna(subset=["headline"])

    # Make sure date is in correct format
    df["date"] = pd.to_datetime(df["date"])

    # Reset index
    df = df.reset_index(drop=True)

    print(f" News data cleaned! {len(df)} rows remaining")
    return df


def analyze_sentiment(df):
    """
    This is the exciting part!
    Reads each headline and gives it a sentiment score
    """
    print(" Running sentiment analysis on news headlines...")

    scores = []
    labels = []

    for headline in df["headline"]:
        # TextBlob reads the headline and gives a score
        analysis = TextBlob(str(headline))
        score = round(analysis.sentiment.polarity, 4)
        scores.append(score)

        # Convert score to a human readable label
        if score >= 0.5:
            labels.append("Very Positive ")
        elif score >= 0.1:
            labels.append("Positive ")
        elif score > -0.1:
            labels.append("Neutral ")
        elif score > -0.5:
            labels.append("Negative ")
        else:
            labels.append("Very Negative ")

    # Add new columns to our dataframe
    df["sentiment_score"] = scores
    df["sentiment_label"] = labels

    print(f" Sentiment analysis complete!")
    print(f"\n Sentiment breakdown:")
    print(df["sentiment_label"].value_counts())
    return df


def transform_all():
    """
    Runs everything in order:
    1. Get raw data
    2. Clean it
    3. Analyze sentiment
    """
    print(" Starting transformation pipeline...\n")

    # Step 1 - Get stock data
    print(" Getting stock data...")
    stocks_df = get_all_stocks()
    stocks_df = clean_stocks(stocks_df)

    # Step 2 - Get news data
    print("\n Getting news data...")
    news_df = get_all_news()
    news_df = clean_news(news_df)

    # Step 3 - Run sentiment analysis on news
    news_df = analyze_sentiment(news_df)

    print("\n All transformations complete!")
    return stocks_df, news_df


# Test it
if __name__ == "__main__":
    stocks_df, news_df = transform_all()

    print("\n Sample stock data:")
    print(stocks_df.head(5))

    print("\n Sample news data with sentiment:")
    print(news_df[["date", "company", "headline", "sentiment_score", "sentiment_label"]].head(5))