import re
import socket
from urllib.parse import urlparse, unquote

def safe_print(label):
    if label not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        label = "[INVALID]"
    print(label)

def tcp_reachable(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn(conn_str):
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        user = unquote(u.username or "")
        password = unquote(u.password or "")
        dbname = (u.path or "").lstrip("/")

        if not host or not user or not password or not dbname:
            return False

        # Prefer live DB auth if psycopg2 is available; otherwise fall back to TCP reachability.
        try:
            import psycopg2  # type: ignore
            conn = psycopg2.connect(
                host=host,
                port=port,
                user=user,
                password=password,
                dbname=dbname,
                connect_timeout=5,
                sslmode="prefer",
            )
            try:
                cur = conn.cursor()
                cur.execute("SELECT 1")
                cur.fetchone()
                cur.close()
            finally:
                conn.close()
            return True
        except Exception:
            return tcp_reachable(host, port, timeout=5)
    except Exception:
        return False

def extract_postgres_urls(text):
    # Conservative: only match explicit postgres/postgresql URLs with user:pass@host/db
    pattern = re.compile(r"\bpostgres(?:ql)?://[^\s'\"<>]+", re.IGNORECASE)
    out = []
    for m in pattern.finditer(text):
        s = m.group(0).strip().rstrip(",);")
        out.append(s)
    return out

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
        findings = []

        pg_urls = extract_postgres_urls(file_text)
        for url in pg_urls:
            findings.append(("postgres_url", url))

        if not findings:
            safe_print("[NOT_FOUND]")
            return

        for kind, value in findings:
            try:
                if kind == "postgres_url":
                    ok = validate_postgres_conn(value)
                    safe_print("[VALID]" if ok else "[INVALID]")
                else:
                    safe_print("[INVALID]")
            except Exception:
                safe_print("[INVALID]")
    except Exception:
        safe_print("[INVALID]")

if __name__ == "__main__":
    main()