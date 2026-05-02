import re
import socket
from urllib.parse import urlparse, unquote

import psycopg2


def parse_pg_url(url: str):
    u = urlparse(url)
    if u.scheme not in ("postgresql", "postgres"):
        return None
    host = u.hostname
    port = u.port or 5432
    user = unquote(u.username) if u.username else None
    password = unquote(u.password) if u.password else None
    dbname = u.path.lstrip("/") if u.path else None
    if not (host and user and password and dbname):
        return None
    return host, port, user, password, dbname


def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False


def validate_postgres(conn_url: str) -> bool:
    parsed = parse_pg_url(conn_url)
    if not parsed:
        return False
    host, port, user, password, dbname = parsed

    if not tcp_reachable(host, port, timeout=5.0):
        return False

    conn = None
    try:
        conn = psycopg2.connect(
            host=host,
            port=int(port),
            user=user,
            password=password,
            dbname=dbname,
            connect_timeout=5,
            sslmode="prefer",
        )
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute("SELECT 1;")
            row = cur.fetchone()
            return bool(row and row[0] == 1)
    except Exception:
        return False
    finally:
        try:
            if conn is not None:
                conn.close()
        except Exception:
            pass


def detect_secrets(text: str):
    findings = []

    # PostgreSQL URL(s)
    pg_urls = set(re.findall(r"\bpostgres(?:ql)?://[^\s'\"<>]+", text))
    for url in pg_urls:
        findings.append(("postgres_url", url))

    return findings


def main():
    file_text = """version: '3.7'

services:

  airflow:
    build: ./dockerfiles/airflow
    restart: always
    environment:
      - INSTALL_MYSQL=y
      - LOAD_EX=n
      - EXECUTOR=Local
      - AIRFLOW_DATABASE_URL=postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
    volumes:
      - ../airflow_/dags:/usr/local/airflow/dags
      - ../scripts:/usr/local/airflow/includes
      - ../traffic_dbt:/usr/local/airflow/traffic_dbt
      - ../data:/usr/local/airflow/data
      - ../airflow_/logs:/opt/airflow/logs
      - ../airflow_/plugins:/opt/airflow/plugins
    ports:
      - "8087:8080"
      - "7211:7211"
      - "9921:9921"
    command: webserver

networks: 
  default: 
    external: 
      name: local_network_1
"""

    findings = detect_secrets(file_text)
    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "postgres_url":
                ok = validate_postgres(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; mark as invalid for the (single) expected output scenario.
        print("[INVALID]")