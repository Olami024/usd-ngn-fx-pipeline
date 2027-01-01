
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


# Locate the project root and load local environment variables.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
ENV_FILE = PROJECT_ROOT / ".env"

load_dotenv(ENV_FILE)


def get_setting(name):
    """Read settings from environment variables or Streamlit Secrets."""
    value = os.getenv(name)

    if value:
        return value

    try:
        import streamlit as st
        return st.secrets.get(name)
    except Exception:
        return None


# Read database configuration.
DB_HOST = get_setting("DB_HOST")
DB_PORT = get_setting("DB_PORT")
DB_NAME = get_setting("DB_NAME")
DB_USER = get_setting("DB_USER")
DB_PASSWORD = get_setting("DB_PASSWORD")


# Validate required settings.
required_settings = {
    "DB_HOST": DB_HOST,
    "DB_PORT": DB_PORT,
    "DB_NAME": DB_NAME,
    "DB_USER": DB_USER,
    "DB_PASSWORD": DB_PASSWORD,
}

missing_settings = [
    name for name, value in required_settings.items()
    if not value
]

if missing_settings:
    raise RuntimeError(
        f"Missing database settings: {', '.join(missing_settings)}. "
        "Configure your .env file or Streamlit Secrets."
    )


# Build the database connection URL safely.
DATABASE_URL = URL.create(
    drivername="postgresql+psycopg",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=int(DB_PORT),
    database=DB_NAME,
)


# Create a reusable SQLAlchemy engine.
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
)


def test_connection():
    """Test PostgreSQL connection and return database identity."""
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT current_database(), current_user;")
        )
        return result.fetchone()


def create_tables():
    """Execute the database schema."""
    schema_path = PROJECT_ROOT / "src" / "database" / "schema.sql"

    with engine.begin() as connection:
        connection.exec_driver_sql(
            schema_path.read_text(encoding="utf-8")
        )

    print("Database tables created successfully.")
