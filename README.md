# USD-NGN FX Data Pipeline

## Project Overview

A Python-based data engineering project that extracts, transforms, and stores USD/NGN exchange rate data from the Central Bank of Nigeria (CBN).

The project aims to provide reliable, structured exchange rate data for analysis and reporting.

## Tech Stack

- **Python** – ETL development
- **Requests** – API extraction
- **Pandas** – Data transformation
- **PostgreSQL** – Data storage
- **SQLAlchemy** – Database connection
- **Pytest** – Automated testing
- **Git and GitHub** – Version control

## Current Pipeline

```text
CBN API → Extraction → Raw JSON → Transformation → Processed CSV → PostgreSQL
```

## Current Status

**Stage 1: Core ETL Reliability — Completed**

- CBN API data extraction
- Raw JSON storage
- Data transformation
- PostgreSQL loading
- Duplicate handling
- Logging and error handling
- 24 automated tests passed
- Manual PostgreSQL verification completed

## Project Roadmap

1. Core ETL reliability
2. Parallel-market exchange rate integration
3. Cloud storage with AWS S3
4. Containerization with Docker
5. Workflow orchestration with Airflow
6. Dashboard development
7. Analytics and data quality
8. Documentation and publication

## Project Goal

To build a reliable and scalable exchange rate data pipeline that supports data analysis and demonstrates practical data engineering skills.
