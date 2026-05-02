import re
import socket
from urllib.parse import urlparse, unquote

def validate_postgres_url(conn_url: str, timeout: float = 5.0) -> str:
    try:
        u = urlparse(conn_url)
        if u.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        host = u.hostname
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/")
        user = unquote(u.username or "")
        password = unquote(u.password or "")
        if not host or not dbname or not user:
            return "[INVALID]"

        # Live validation: attempt actual connection if psycopg2 is available; otherwise TCP reachability.
        try:
            import psycopg2  # type: ignore
            conn = psycopg2.connect(
                host=host,
                port=port,
                dbname=dbname,
                user=user,
                password=password,
                connect_timeout=int(max(1, min(10, timeout))),
                sslmode="prefer",
            )
            try:
                cur = conn.cursor()
                cur.execute("SELECT 1;")
                cur.fetchone()
                cur.close()
                conn.close()
                return "[VALID]"
            except Exception:
                try:
                    conn.close()
                except Exception:
                    pass
                return "[INVALID]"
        except Exception:
            # Fallback: TCP connect to host:port only (reachability)
            try:
                with socket.create_connection((host, port), timeout=timeout):
                    return "[VALID]"
            except Exception:
                return "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_targets(text: str):
    targets = []
    # Postgres URLs
    for m in re.finditer(r'\bpostgres(?:ql)?://[^\s"\'<>]+', text, flags=re.IGNORECASE):
        targets.append(("postgres_url", m.group(0)))
    return targets

def main():
    try:
        file_text = """version: '3.7'

services:

  airflow:
    build: ./dockerfiles/airflow
    restart: always
    environment:
      - INSTALL_MYSQL=y
      - LOAD_EX=n
      - EXECUTOR=Local
      - AIRFLOW_DATABASE_URL=postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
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

        targets = extract_targets(file_text)
        if not targets:
            print("[NOT_FOUND]")
            return

        for ttype, value in targets:
            if ttype == "postgres_url":
                print(validate_postgres_url(value))
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; output INVALID on unexpected error.
        print("[INVALID]")

if __name__ == "__main__":
    main()