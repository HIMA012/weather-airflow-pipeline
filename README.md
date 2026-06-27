# 🌤️ Weather ETL Pipeline with Apache Airflow
# Built by Ibrahim — Data Engineering Portfolio
An automated data pipeline that fetches real-time weather data for **10 Gulf & North Africa cities** every 6 hours using **Apache Airflow**, transforms it with Python & Pandas, and loads it into **PostgreSQL**.

> Project 2 in a Data Engineering Portfolio — demonstrates Airflow orchestration, DAG scheduling, retries, and XCom.

---

## 🏗️ Architecture

![Weather ETL Pipeline Architecture](assets/weather-etl.png)

---

## 🌍 Cities Tracked

| City | Country | | City | Country |
|------|---------|---|------|---------|
| Riyadh | 🇸🇦 Saudi Arabia | | Kuwait City | 🇰🇼 Kuwait |
| Jeddah | 🇸🇦 Saudi Arabia | | Doha | 🇶🇦 Qatar |
| Dubai | 🇦🇪 UAE | | Manama | 🇧🇭 Bahrain |
| Abu Dhabi | 🇦🇪 UAE | | Muscat | 🇴🇲 Oman |
| Khartoum | 🇸🇩 Sudan | | Cairo | 🇪🇬 Egypt |

---

## 🛠️ Tech Stack

| Tool | Purpose |
|------|---------|
| Apache Airflow 2.8 | Pipeline orchestration, scheduling, monitoring |
| OpenWeather API | Free weather data source |
| Python + Pandas | Data extraction and transformation |
| PostgreSQL | Structured storage |
| psycopg2 | PostgreSQL connector |
| Docker Compose | Local Airflow environment |

---

## 📊 Data Collected

Each pipeline run stores **10 rows** (one per city):

| Column | Description |
|--------|-------------|
| `temperature_c` | Current temperature in Celsius |
| `feels_like_c` | Perceived temperature |
| `heat_index_diff` | Difference between feels_like and actual (enriched) |
| `humidity_pct` | Relative humidity % |
| `wind_speed_ms` | Wind speed in m/s |
| `weather_description` | e.g. "clear sky", "light rain" |
| `temp_category` | extreme_heat / very_hot / hot / warm / mild / cold |
| `humidity_category` | very_humid / humid / moderate / dry |
| `wind_category` | strong / moderate / light / calm |
| `extracted_at` | Timestamp of each DAG run |

---

## ✈️ Airflow Concepts Demonstrated

| Concept | Where |
|---------|-------|
| `@dag` / `@task` decorators | `dags/weather_dag.py` |
| `schedule` (cron) | `0 */6 * * *` — every 6 hours |
| `retries` + `retry_delay` | 3 retries, 5 min apart |
| `XCom` | Automatic via TaskFlow API |
| `catchup=False` | No backfill on startup |
| `tags` | Filter DAGs in Airflow UI |
| `default_args` | Shared config across tasks |

---

## 📁 Project Structure

```
weather-airflow-pipeline/
│
├── dags/
│   └── weather_dag.py         ← Airflow DAG definition (main file)
│
├── src/
│   ├── __init__.py
│   ├── extract.py             ← Calls OpenWeather API for 10 cities
│   ├── transform.py           ← Cleans and enriches data
│   └── load.py                ← Inserts into PostgreSQL
│
├── sql/
│   └── create_tables.sql      ← Schema + useful queries
│
├── logs/                      ← Airflow task logs (git-ignored)
├── plugins/                   ← Airflow plugins (empty)
│
├── docker-compose.yml         ← Runs Airflow locally
├── .env.example               ← Credentials template
├── requirements.txt
└── README.md
```

---

## 🚀 Quick Start

### Prerequisites
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running
- PostgreSQL installed (pgAdmin)
- Free [OpenWeather API key](https://openweathermap.org/api) (takes ~2 min to create)

### Step 1 — Create the weather database in pgAdmin
```sql
CREATE DATABASE weather_db;
```
Then run the contents of `sql/create_tables.sql` to create the table.

### Step 2 — Configure environment variables
```bash
cp .env.example .env
# Open .env and fill in your OpenWeather API key and PostgreSQL password
```

### Step 3 — Start Airflow
```bash
docker-compose up -d
```
First startup takes ~3 minutes (downloads images + installs packages).

### Step 4 — Open Airflow UI
```
http://localhost:8080
Username: airflow
Password: airflow
```

### Step 5 — Trigger the DAG
1. Find `weather_etl_pipeline` in the DAG list
2. Toggle it **ON** (blue switch)
3. Click the ▶️ **Trigger** button to run it manually
4. Watch the tasks turn green in the Graph view

### Step 6 — Verify data in pgAdmin
```sql
SELECT city, temperature_c, humidity_pct, temp_category, extracted_at
FROM weather_readings
ORDER BY extracted_at DESC, temperature_c DESC;
```

---


## 🔍 Useful SQL Queries

```sql
-- Latest readings for all cities
SELECT city, temperature_c, humidity_pct, temp_category, extracted_at
FROM weather_readings
ORDER BY extracted_at DESC, temperature_c DESC
LIMIT 10;

-- Average temperature per city over the last 7 days
SELECT city,
       ROUND(AVG(temperature_c)::numeric, 1) AS avg_temp,
       ROUND(MAX(temperature_c)::numeric, 1) AS max_temp
FROM weather_readings
WHERE extracted_at >= NOW() - INTERVAL '7 days'
GROUP BY city
ORDER BY avg_temp DESC;

-- Hottest moment per city ever recorded
SELECT DISTINCT ON (city)
    city, temperature_c, extracted_at
FROM weather_readings
ORDER BY city, temperature_c DESC;
```

---

## 🛑 Stop Airflow
```bash
docker-compose down
```

---


