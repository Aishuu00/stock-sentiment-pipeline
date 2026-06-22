from dotenv import load_dotenv
import os

load_dotenv()  # opens and reads your .env file

# API Keys
ALPHA_VANTAGE_KEY = os.getenv("ALPHA_VANTAGE_KEY")
FINNHUB_KEY       = os.getenv("FINNHUB_KEY")

# Database
DB_HOST     = os.getenv("DB_HOST")
DB_NAME     = os.getenv("DB_NAME")
DB_USER     = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

# TEMPORARY TEST
print("Alpha Vantage Key:", ALPHA_VANTAGE_KEY)
print("Finnhub Key:", FINNHUB_KEY)
print("Database:", DB_NAME)
print("✅ config.py is working!")