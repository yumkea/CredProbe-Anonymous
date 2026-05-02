import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(url: str) -> bool:
    try:
        u = urlparse(url)
        host = u.hostname
        port = u.port or 5432
        if not host:
            return False
        # Live validation: try actual DB connection and SELECT 1
        try:
            import psycopg2
            conn = psycopg2.connect(
                dbname=(u.path or "").lstrip("/") or None,
                user=u.username,
                password=u.password,
                host=host,
                port=port,
                connect_timeout=5,
                sslmode="prefer",
            )
            try:
                cur = conn.cursor()
                cur.execute("SELECT 1")
                row = cur.fetchone()
                cur.close()
                return row is not None and row[0] == 1
            finally:
                conn.close()
        except Exception:
            # If driver is missing or auth fails, treat as invalid.
            # Still avoid crashing; also do not treat as VALID based only on TCP reachability.
            return False
    except Exception:
        return False

def main():
    labels = []

    content = """version: '3.7'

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

    # Detect PostgreSQL connection string
    pg_urls = set(re.findall(r"(postgresql://[^\s'\"<>]+|postgres://[^\s'\"<>]+)", content))
    for pg in pg_urls:
        try:
            labels.append("[VALID]" if validate_postgres_conn(pg) else "[INVALID]")
        except Exception:
            labels.append("[INVALID]")

    if not labels:
        print("[NOT_FOUND]")
        return

    for lab in labels:
        print(lab)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; do not print [ERROR]
        print("[INVALID]")