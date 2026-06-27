import psycopg2
from psycopg2.extras import execute_values
import pandas as pd
import os
import logging
from dotenv import load_dotenv

load_dotenv()

COLUMNS = [
    "city", "country",
    "temperature_c", "feels_like_c", "temp_min_c", "temp_max_c", "heat_index_diff",
    "humidity_pct", "pressure_hpa", "visibility_m",
    "wind_speed_ms", "wind_direction_deg",
    "weather_main", "weather_description", "clouds_pct",
    "temp_category", "humidity_category", "wind_category",
    "extracted_at",
]


def get_db_connection():
    """
    Create a PostgreSQL connection using environment variables.
    When running inside Docker, DB_HOST should be 'host.docker.internal'
    to reach the host machine's PostgreSQL.
    """
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME", "weather_db"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD"),
    )


def load_to_postgres(df: pd.DataFrame) -> int:
    
    conn = None
    cur  = None

    try:
        conn = get_db_connection()
        cur  = conn.cursor()

        values = [
            tuple(row[col] for col in COLUMNS)
            for _, row in df.iterrows()
        ]

        insert_query = f"""
            INSERT INTO weather_readings ({', '.join(COLUMNS)})
            VALUES %s
        """
        execute_values(cur, insert_query, values)
        conn.commit()

        logging.info(f"Inserted {len(values)} rows into weather_readings")
        return len(values)

    except psycopg2.OperationalError as e:
        logging.error(f"Cannot connect to PostgreSQL: {e}")
        logging.error(
            "If running in Docker, make sure DB_HOST=host.docker.internal "
            "and PostgreSQL allows connections from Docker (pg_hba.conf)."
        )
        raise
    except Exception as e:
        if conn:
            conn.rollback()
        logging.error(f"Load error: {e}")
        raise
    finally:
        if cur:  cur.close()
        if conn: conn.close()
