 Stock Market & News Sentiment ETL Pipeline

An end-to-end ETL pipeline that investigates whether financial news sentiment correlates with stock price movements for 5 major companies (Apple, Tesla, Microsoft, NVIDIA, Amazon).

 Business Case


Does positive or negative news actually move stock prices?



This pipeline collects daily stock prices and recent news headlines, scores each headline using NLP sentiment analysis, and visualizes the relationship between sentiment and price movement — giving analysts a data-driven way to explore market reactions to news.


 Architecture

┌─────────────────────┐     ┌─────────────────────┐
│   Alpha Vantage API  │     │     Finnhub API      │
│   (stock prices)     │     │   (news headlines)   │
└──────────┬───────────┘     └──────────┬───────────┘
           │                            │
           ▼                            ▼
┌─────────────────────────────────────────────────────┐
│              EXTRACT (Python + requests)             │
│        extract_stocks.py | extract_news.py           │
│   Includes local CSV cache fallback for API limits    │
└──────────────────────────┬────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────┐
│         TRANSFORM (Pandas + TextBlob NLP)             │
│   Data cleaning · Deduplication · Sentiment scoring   │
└──────────────────────────┬────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────┐
│                LOAD (PostgreSQL)                       │
│      stock_prices table  |  news_sentiment table      │
└──────────────────────────┬────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────┐
│       ORCHESTRATION (Apache Airflow + Docker)          │
│   Daily scheduled DAG: extract → transform → load     │
└──────────────────────────┬────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────┐
│                VISUALIZATION (Power BI)                │
│   Stock trends · Sentiment breakdown · Correlation     │
└─────────────────────────────────────────────────────┘

## Tech Stack

| Layer | Tool |
|---|---|
| Extraction | Python, `requests` |
| Transformation | `pandas`, `TextBlob` (NLP sentiment analysis) |
| Storage | PostgreSQL |
| Orchestration | Apache Airflow |
| Containerization | Docker, Docker Compose |
| Visualization | Power BI |
| Secrets management | `python-dotenv`, `.env` |


## Project Structure

stock-sentiment-pipeline/
├── extract/
│   ├── extract_stocks.py      # Pulls daily prices from Alpha Vantage
│   └── extract_news.py        # Pulls news headlines from Finnhub
├── transform/
│   └── transform.py           # Cleans data + runs sentiment analysis
├── load/
│   └── load.py                 # Loads cleaned data into PostgreSQL
├── orchestration/
│   └── pipeline_dag.py         # Airflow DAG definition
├── data_cache/                 # Local fallback cache (avoids API rate limits)
├── Dockerfile                  # Custom Airflow image with project dependencies
├── docker-compose.yml          # Multi-container orchestration (Airflow + Postgres)
├── config.py                   # Loads credentials from .env
├── requirements.txt
└── .env                         # API keys & DB credentials (not committed)

## Companies Tracked

Apple (AAPL) · Tesla (TSLA) · Microsoft (MSFT) · NVIDIA (NVDA) · Amazon (AMZN)


## Running the Project

### 1. Clone & set up environment

git clone https://github.com/Aishuu00/stock-sentiment-pipeline.git
cd stock-sentiment-pipeline
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt


### 2. Add your credentials
Create a `.env` file:
ALPHA_VANTAGE_KEY=your_key
FINNHUB_KEY=your_key
DB_HOST=localhost
DB_NAME=stock_sentiment_db
DB_USER=postgres
DB_PASSWORD=your_password

### 3. Run manually

python load/load.py


### 4. Or run with Airflow + Docker (automated daily pipeline)

docker-compose up -d

Then visit `http://localhost:8080` (login: admin/admin) and trigger the `stock_sentiment_pipeline` DAG.

## Dashboard Highlights

- **Stock Overview** — price trends, daily % change, trading volume per company
- **News Sentiment Analysis** — sentiment distribution, average score by company
- **Sentiment vs Price Impact** — scatter plot and comparison table testing whether sentiment correlates with price movement

## Resilience Features

- Automatic fallback to cached data if the Alpha Vantage API rate limit is reached
- Retry logic configured in Airflow for transient failures
- Containerized environment ensures consistent behavior across machines

## Author

Built as part of MADSC301 — Business Intelligence, EU Business School Munich.


