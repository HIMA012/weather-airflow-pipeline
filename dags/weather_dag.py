

import sys
import os
import logging
from datetime import datetime, timedelta

import pandas as pd
from airflow.decorators import dag, task


sys.path.insert(0, "/opt/airflow")

from src.extract import extract_weather_data, GULF_CITIES
from src.transform import transform_weather_data
from src.load import load_to_postgres



default_args = {
    "owner":             "ibrahim",
    "depends_on_past":   False,
    "email_on_failure":  False,
    "email_on_retry":    False,
    "retries":           3,               # retry 3 times if a task fails
    "retry_delay":       timedelta(minutes=5),  # wait 5 min between retries
}


# daf definition
@dag(
    dag_id="weather_etl_pipeline",
    default_args=default_args,
    description="ETL pipeline — Gulf & North Africa weather every 6 hours",
    schedule="0 */6 * * *",   # 00:00  06:00  12:00  18:00 UTC
    start_date=datetime(2024, 1, 1),
    catchup=False,                      # don't backfill past runs
    tags=["etl", "weather", "openweather", "portfolio"],
)
def weather_etl_pipeline():
   

    # ── TASK 1: Extract
    @task(task_id="extract_weather")
    def extract() -> list:
        
        logging.info(
            f"Starting extraction for {len(GULF_CITIES)} cities: "
            + ", ".join(c["name"] for c in GULF_CITIES)
        )
        raw_data = extract_weather_data(GULF_CITIES)
        logging.info(f"Extracted {len(raw_data)} city records")
        return raw_data

    # ── TASK 2: Transform 
    @task(task_id="transform_weather")
    def transform(raw_data: list) -> list:
        """
        Clean the raw API data, add enriched columns,
        and return as a list of dicts (XCom-serializable).
        """
        df = transform_weather_data(raw_data)

        # Convert datetime to string for XCom JSON serialization
        records = df.to_dict("records")
        for rec in records:
            if hasattr(rec.get("extracted_at"), "isoformat"):
                rec["extracted_at"] = rec["extracted_at"].isoformat()

        logging.info(f"Transformed {len(records)} records")
        return records

    # ── TASK 3: Load
    @task(task_id="load_weather")
    def load(records: list) -> int:
        """
        Insert transformed records into PostgreSQL.
        TaskFlow API automatically pulls records from XCom.
        """
        df = pd.DataFrame(records)
        df["extracted_at"] = pd.to_datetime(df["extracted_at"])

        rows_inserted = load_to_postgres(df)
        logging.info(f"Pipeline complete — {rows_inserted} rows loaded")
        return rows_inserted

   
    raw      = extract()
    cleaned  = transform(raw)
    load(cleaned)



weather_etl_pipeline()
