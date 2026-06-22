# pipeline_dag.py
# This is our Airflow DAG — it runs our pipeline automatically every day

from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys
sys.path.append('/opt/airflow/project')

# Import our functions
from extract.extract_stocks import get_all_stocks
from extract.extract_news import get_all_news
from transform.transform import transform_all
from load.load import load_all

# Default settings for our DAG
default_args = {
    'owner': 'airflow',
    'retries': 1,                           # retry once if it fails
    'retry_delay': timedelta(minutes=5),    # wait 5 mins before retry
}

# Define the DAG
with DAG(
    dag_id='stock_sentiment_pipeline',       # name of our pipeline
    default_args=default_args,
    description='Daily stock and news sentiment ETL pipeline',
    schedule_interval='0 18 * * *',          # runs every day at 6PM
    start_date=datetime(2024, 1, 1),
    catchup=False,
) as dag:

    # Task 1 — Extract stock prices
    def extract_stocks_task():
        print(" Extracting stock data...")
        data = get_all_stocks()
        print(f" Got {len(data)} rows of stock data")

    # Task 2 — Extract news
    def extract_news_task():
        print(" Extracting news data...")
        data = get_all_news()
        print(f" Got {len(data)} news articles")

    # Task 3 — Transform and load
    def transform_load_task():
        print(" Transforming and loading data...")
        stocks_df, news_df = transform_all()
        load_all(stocks_df, news_df)
        print(" Data loaded successfully!")

    # Register tasks with Airflow
    t1 = PythonOperator(
        task_id='extract_stocks',
        python_callable=extract_stocks_task,
    )

    t2 = PythonOperator(
        task_id='extract_news',
        python_callable=extract_news_task,
    )

    t3 = PythonOperator(
        task_id='transform_and_load',
        python_callable=transform_load_task,
    )

    # Set the order — t1 runs first, then t2, then t3
    t1 >> t2 >> t3