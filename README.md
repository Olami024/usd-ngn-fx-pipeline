# 🇳🇬 Nigeria FX Intelligence: USD/NGN Data Pipeline

## Project Overview

Nigeria FX Intelligence is a Python-based data engineering and analytics project that extracts, transforms, stores, and visualises USD/NGN exchange rate data from official and parallel-market sources.

The project integrates exchange rate data from the Central Bank of Nigeria (CBN) and a parallel-market data source to provide structured information for historical analysis, market comparison, and reporting.

It demonstrates an end-to-end data engineering workflow, from API extraction and data transformation to database storage, workflow orchestration, and interactive visualisation.

## Project Objectives

- Automate the collection of USD/NGN exchange rate data.
- Integrate official and parallel-market exchange rate sources.
- Build reliable ETL workflows using Python.
- Store structured exchange rate observations in PostgreSQL.
- Automate pipeline execution using Apache Airflow.
- Develop an interactive dashboard for exchange rate analysis.
- Examine differences between official and parallel-market exchange rates.
- Apply data quality checks and automated testing.

## System Architecture

```text
          DATA SOURCES
        ┌───────────────┐
        │ CBN API       │
        │ Parallel FX   │
        │ Source        │
        └───────┬───────┘
                │
                ▼
          DATA EXTRACTION
        ┌───────────────┐
        │ Python        │
        │ Requests      │
        │ Raw JSON      │
        └───────┬───────┘
                │
                ▼
         DATA TRANSFORMATION
        ┌───────────────┐
        │ Pandas        │
        │ Cleaning     │
        │ Validation   │
        │ Processed CSV│
        └───────┬───────┘
                │
                ▼
          DATA LOADING
        ┌───────────────┐
        │ PostgreSQL    │
        │ fx_rates      │
        └───────┬───────┘
                │
                ▼
          VISUALISATION
        ┌───────────────┐
        │ Streamlit     │
        │ Plotly        │
        │ FX Dashboard  │
        └───────────────┘

       ORCHESTRATION
       Apache Airflow
       (Docker)
```

Apache Airflow orchestrates the extraction, transformation, and loading tasks.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | ETL development |
| Requests | API and data extraction |
| Pandas | Data transformation |
| PostgreSQL | Relational database |
| SQLAlchemy | Database connectivity |
| Psycopg | PostgreSQL driver |
| Apache Airflow | Workflow orchestration |
| Docker | Airflow containerisation |
| Streamlit | Interactive dashboard |
| Plotly | Data visualisation |
| Pytest | Automated testing |
| Git and GitHub | Version control |

## Data Sources

### 1. Central Bank of Nigeria

Provides official USD/NGN exchange rate observations, including:

- Closing rate
- Highest rate
- Lowest rate
- Simple average
- Weighted average

### 2. Parallel Market

Provides parallel-market buy and sell exchange rate observations.

The available records are stored separately from official rates to preserve the distinction between the two market segments.

**Data limitation:** Parallel-market observations are currently sparse and do not necessarily cover the same dates as CBN observations. Comparisons must therefore account for differences in observation dates.

## ETL Pipeline

The project implements separate extraction, transformation, and loading workflows for the two data sources.

### Extraction
- Retrieves CBN exchange rate data.
- Retrieves parallel-market exchange rate data.
- Saves raw responses as timestamped JSON files.

### Transformation
- Processes raw JSON records using Pandas.
- Standardises exchange rate fields.
- Organises observations by market type and rate type.
- Saves transformed records as CSV files.

### Loading
- Loads processed records into PostgreSQL.
- Uses SQLAlchemy and Psycopg for database operations.
- Handles duplicate records to maintain data consistency.

## Workflow Orchestration

Apache Airflow manages the automated execution of the pipeline.

**DAG ID:** `usd_ngn_fx_pipeline`

**Schedule:** Daily at 08:00 Africa/Lagos time.

The workflow contains six tasks:

1. Extract CBN rates.
2. Extract parallel-market rates.
3. Transform CBN data.
4. Transform parallel-market data.
5. Load CBN records.
6. Load parallel-market records.

The extraction tasks run independently, followed by their corresponding transformation and loading tasks.

## Database Design

The project uses PostgreSQL with a central `fx_rates` table.

Key fields include:

- `id`
- `source`
- `market_type`
- `base_currency`
- `quote_currency`
- `rate_type`
- `rate`
- `observation_date`
- `source_record_id`
- `source_url`

The schema supports the storage of official and parallel-market observations in a consistent relational structure.

## Interactive Dashboard

The Streamlit application provides an analytical interface for exploring USD/NGN exchange rate movements.

### Dashboard Sections

1. **Overview:** Displays key official and parallel-market exchange rate indicators.
2. **Market Trends:** Compares CBN closing rates with parallel-market midpoint rates.
3. **Rate Analysis:** Examines CBN closing, highest, lowest, simple average, and weighted average rates.
4. **Data Explorer:** Supports record exploration, filtering, searching, and CSV downloads.
5. **Data Quality:** Provides information about source coverage, observation dates, and data freshness.

The dashboard uses Plotly for interactive visualisations.

The Airflow DAG is maintained separately in the Airflow DAG directory.

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd usd-ngn-fx-pipeline
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

Configure the following variables:

```text
DB_HOST=your_database_host
DB_PORT=5432
DB_NAME=your_database_name
DB_USER=your_database_user
DB_PASSWORD=your_database_password
```

Never commit `.env` or database credentials to GitHub.

### 5. Initialise the database

Use the SQL schema provided in:

```text
src/database/schema.sql
```

### 6. Run the Streamlit dashboard

```bash
python -m streamlit run dashboard/app.py
```

### 7. Run automated tests

```bash
pytest -v
```

## Data Limitations

- Parallel-market data availability is limited and observations may be irregular.
- Official and parallel-market observations may have different dates.
- Missing dates should not be interpreted as zero exchange rates.
- The parallel-market source requires further reliability and methodology assessment.
- Historical observations reflect the source data available at the time of collection.

## Future Improvements

- Migrate PostgreSQL to managed cloud infrastructure.
- Deploy the dashboard using Streamlit Community Cloud.
- Establish cloud-based ETL scheduling.
- Expand data quality monitoring.
- Improve source coverage and historical completeness.
- Introduce additional analytical indicators and reporting features.

## Project Goal

To develop a reliable and maintainable foreign exchange data pipeline that supports analysis of Nigeria's USD/NGN exchange rate market while demonstrating practical skills in data engineering, database management, workflow orchestration, and data visualisation.

---

**Project:** Nigeria FX Intelligence  
**Focus:** Data Engineering · Foundational Financial Data Analytics · Workflow Automation  
**Currency Pair:** USD/NGN