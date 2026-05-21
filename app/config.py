# app/config.py
import os
from dotenv import load_dotenv

load_dotenv()

PG_CONFIG = {
    "host":     os.getenv("PG_HOST", "127.0.0.1"),
    "port":     os.getenv("PG_PORT", "5432"),
    "database": os.getenv("PG_DATABASE", "hubwash_test_db"),
    "user":     os.getenv("PG_USER", "postgres"),
    "password": os.getenv("PG_PASSWORD", ""),
    "schema":   os.getenv("PG_SCHEMA", "public")
}

API_BASE_PATH = os.getenv("API_BASE_PATH", "/HUBWASH_API/api")

ALLOWED_ORIGINS = [
    o.strip()
    for o in os.getenv("ALLOWED_ORIGINS", "http://localhost:5173,http://localhost:3000").split(",")
    if o.strip()
]

COOKIE_SECURE   = os.getenv("COOKIE_SECURE", "false").lower() == "true"
COOKIE_SAMESITE = os.getenv("COOKIE_SAMESITE", "lax")


def get_pg_connection_string() -> str:
    return (
        f"host={PG_CONFIG['host']} port={PG_CONFIG['port']} "
        f"dbname={PG_CONFIG['database']} user={PG_CONFIG['user']} "
        f"password={PG_CONFIG['password']}"
    )
