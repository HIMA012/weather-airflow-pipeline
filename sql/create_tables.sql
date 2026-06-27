-- ============================================================
--  Weather ETL Pipeline — Database Schema
--  Run this ONCE in pgAdmin on your weather_db database
-- ============================================================

-- Step 1: Create the database (run separately)
-- CREATE DATABASE weather_db;

-- Step 2: Create the main table
CREATE TABLE IF NOT EXISTS weather_readings (
    id                   SERIAL          PRIMARY KEY,

    -- Location
    city                 VARCHAR(100)    NOT NULL,
    country              VARCHAR(10)     NOT NULL,

    -- Temperature (Celsius)
    temperature_c        DECIMAL(5, 2),
    feels_like_c         DECIMAL(5, 2),
    temp_min_c           DECIMAL(5, 2),
    temp_max_c           DECIMAL(5, 2),
    heat_index_diff      DECIMAL(5, 2),  -- feels_like minus actual temp

    -- Atmosphere
    humidity_pct         INTEGER,
    pressure_hpa         INTEGER,
    visibility_m         INTEGER,

    -- Wind
    wind_speed_ms        DECIMAL(5, 2),
    wind_direction_deg   INTEGER,

    -- Sky conditions
    weather_main         VARCHAR(50),    -- e.g. "Clear", "Rain", "Clouds"
    weather_description  VARCHAR(100),   -- e.g. "clear sky", "light rain"
    clouds_pct           INTEGER,

    -- Enriched categories (added during Transform)
    temp_category        VARCHAR(20)     CHECK (temp_category IN (
                             'extreme_heat','very_hot','hot','warm','mild','cold')),
    humidity_category    VARCHAR(20)     CHECK (humidity_category IN (
                             'very_humid','humid','moderate','dry')),
    wind_category        VARCHAR(20)     CHECK (wind_category IN (
                             'strong','moderate','light','calm')),

    -- Metadata
    extracted_at         TIMESTAMP       DEFAULT CURRENT_TIMESTAMP
);

-- Step 3: Indexes for common query patterns
CREATE INDEX IF NOT EXISTS idx_weather_city         ON weather_readings(city);
CREATE INDEX IF NOT EXISTS idx_weather_country      ON weather_readings(country);
CREATE INDEX IF NOT EXISTS idx_weather_extracted_at ON weather_readings(extracted_at);
CREATE INDEX IF NOT EXISTS idx_weather_temp_cat     ON weather_readings(temp_category);


-- ============================================================
--  Useful Queries (run after data is loaded)
-- ============================================================

-- Latest snapshot — all cities
-- SELECT city, temperature_c, humidity_pct, weather_description, temp_category, extracted_at
-- FROM weather_readings
-- ORDER BY extracted_at DESC, temperature_c DESC
-- LIMIT 10;

-- Hottest city right now
-- SELECT city, temperature_c, feels_like_c, heat_index_diff
-- FROM weather_readings
-- ORDER BY extracted_at DESC, temperature_c DESC
-- LIMIT 1;

-- Average temperature per city (last 7 days)
-- SELECT city, ROUND(AVG(temperature_c)::numeric, 1) AS avg_temp,
--        ROUND(MAX(temperature_c)::numeric, 1) AS max_temp,
--        ROUND(MIN(temperature_c)::numeric, 1) AS min_temp
-- FROM weather_readings
-- WHERE extracted_at >= NOW() - INTERVAL '7 days'
-- GROUP BY city
-- ORDER BY avg_temp DESC;

-- How many times has each DAG run?
-- SELECT DATE(extracted_at) AS run_date,
--        COUNT(DISTINCT extracted_at) AS dag_runs,
--        COUNT(*) AS total_readings
-- FROM weather_readings
-- GROUP BY DATE(extracted_at)
-- ORDER BY run_date DESC;

-- Cities with extreme heat in the last 24h
-- SELECT city, temperature_c, extracted_at
-- FROM weather_readings
-- WHERE temp_category = 'extreme_heat'
--   AND extracted_at >= NOW() - INTERVAL '24 hours'
-- ORDER BY temperature_c DESC;
