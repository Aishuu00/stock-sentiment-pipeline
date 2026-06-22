# load.py
# This file saves our cleaned data into PostgreSQL

import psycopg2
from psycopg2 import sql
import pandas as pd
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def connect_to_db():
    """
    Creates a connection to PostgreSQL
    """
    conn = psycopg2.connect(
        host=config.DB_HOST,
        database=config.DB_NAME,
        user=config.DB_USER,
        password=config.DB_PASSWORD
    )
    print(" Connected to database!")
    return conn


def create_tables():
    """
    Creates our 2 tables in PostgreSQL
    if they don't already exist
    """
    conn = connect_to_db()
    cursor = conn.cursor()

    # Create stock_prices table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS stock_prices (
            id SERIAL PRIMARY KEY,
            date DATE,
            symbol VARCHAR(10),
            company VARCHAR(50),
            open FLOAT,
            high FLOAT,
            low FLOAT,
            close FLOAT,
            volume BIGINT,
            price_change_pct FLOAT
        )
    """)

    # Create news_sentiment table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS news_sentiment (
            id SERIAL PRIMARY KEY,
            date DATE,
            symbol VARCHAR(10),
            company VARCHAR(50),
            headline TEXT,
            source VARCHAR(100),
            url TEXT,
            sentiment_score FLOAT,
            sentiment_label VARCHAR(50)
        )
    """)

    conn.commit()
    cursor.close()
    conn.close()
    print(" Tables created successfully!")


def save_stocks(df):
    """
    Saves stock price data into stock_prices table
    """
    conn = connect_to_db()
    cursor = conn.cursor()

    print(f" Saving {len(df)} stock rows to database...")

    for _, row in df.iterrows():
        cursor.execute("""
            INSERT INTO stock_prices 
                (date, symbol, company, open, high, low, close, volume, price_change_pct)
            VALUES 
                (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            row["date"],
            row["symbol"],
            row["company"],
            row["open"],
            row["high"],
            row["low"],
            row["close"],
            row["volume"],
            row["price_change_pct"]
        ))

    conn.commit()
    cursor.close()
    conn.close()
    print(" Stock data saved!")


def save_news(df):
    """
    Saves news + sentiment data into news_sentiment table
    """
    conn = connect_to_db()
    cursor = conn.cursor()

    print(f" Saving {len(df)} news articles to database...")

    for _, row in df.iterrows():
        cursor.execute("""
            INSERT INTO news_sentiment
                (date, symbol, company, headline, source, url, sentiment_score, sentiment_label)
            VALUES
                (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            row["date"],
            row["symbol"],
            row["company"],
            row["headline"],
            row["source"],
            row["url"],
            row["sentiment_score"],
            row["sentiment_label"]
        ))

    conn.commit()
    cursor.close()
    conn.close()
    print(" News data saved!")


def load_all(stocks_df, news_df):
    """
    Runs everything in order:
    1. Create tables
    2. Save stocks
    3. Save news
    """
    print(" Starting load pipeline...\n")
    create_tables()
    save_stocks(stocks_df)
    save_news(news_df)
    print("\n All data loaded into PostgreSQL!")


# Test it
if __name__ == "__main__":
    from transform.transform import transform_all

    stocks_df, news_df = transform_all()
    load_all(stocks_df, news_df)