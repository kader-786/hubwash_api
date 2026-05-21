# app/db.py
import psycopg2
from psycopg2 import pool
from psycopg2.extras import RealDictCursor
from contextlib import contextmanager
from app.config import get_pg_connection_string, PG_CONFIG
import logging

logger = logging.getLogger(__name__)

connection_pool = None


def initialize_connection_pool(minconn=1, maxconn=20):
    global connection_pool
    try:
        connection_pool = pool.SimpleConnectionPool(
            minconn,
            maxconn,
            get_pg_connection_string()
        )
        if connection_pool:
            logger.info("PostgreSQL connection pool created successfully")
    except Exception as e:
        logger.error(f"Error creating connection pool: {e}")
        raise


def get_connection_pool():
    global connection_pool
    if connection_pool is None:
        initialize_connection_pool()
    return connection_pool


@contextmanager
def get_db_connection():
    pool = get_connection_pool()
    conn = pool.getconn()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        pool.putconn(conn)


def get_db_connection_direct():
    return psycopg2.connect(get_pg_connection_string())


def call_function(conn, function_name: str, params: dict = None):
    """
    Call a PostgreSQL function and return result(s).

    - Single-column result (JSON functions): returns the parsed value
    - Multi-column result (TABLE functions): returns list of dicts
    """
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(f"SET search_path TO {PG_CONFIG['schema']}, public")

            if params:
                placeholders = ', '.join([f'%({key})s' for key in params.keys()])
                sql = f"SELECT * FROM {function_name}({placeholders})"
                cursor.execute(sql, params)
            else:
                sql = f"SELECT * FROM {function_name}()"
                cursor.execute(sql)

            results = cursor.fetchall()

            if not results:
                return None

            if len(cursor.description) == 1:
                if len(results) == 1:
                    return list(results[0].values())[0]
                else:
                    return [list(row.values())[0] for row in results]
            else:
                return [dict(row) for row in results]

    except Exception as e:
        logger.error(f"Error calling function {function_name}: {e}")
        raise


def execute_query(conn, query: str, params: tuple = None):
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(query, params)
            if cursor.description:
                results = cursor.fetchall()
                return [dict(row) for row in results]
            return []
    except Exception as e:
        logger.error(f"Error executing query: {e}")
        raise
