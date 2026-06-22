FROM apache/airflow:2.7.0

# Switch to root to install system dependencies
USER root

# Switch back to airflow user to install Python packages
USER airflow

# Install our required Python libraries
RUN pip install --no-cache-dir \
    textblob \
    pandas \
    psycopg2-binary \
    python-dotenv \
    requests \
    alpha_vantage