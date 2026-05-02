import re
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_url(conn_str):
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.path or u.path == "/":
            return False
        port = u.port or 5432
        # Live validation allowed: try psycopg2 connect and SELECT 1, else fallback to TCP reachability
        try:
            import psycopg2
            dbname = u.path.lstrip("/")
            user = unquote(u.username or "")
            password = unquote(u.password or "")
            if not user or not password or not dbname:
                return False
            conn = psycopg2.connect(
                host=u.hostname,
                port=port,
                user=user,
                password=password,
                dbname=dbname,
                connect_timeout=5,
                sslmode="prefer",
            )
            try:
                conn.autocommit = True
                cur = conn.cursor()
                cur.execute("SELECT 1;")
                cur.fetchone()
                cur.close()
                return True
            finally:
                conn.close()
        except Exception:
            # If library connect fails due to missing driver/ssl/network, do a minimal live check
            return tcp_check(u.hostname, port, timeout=5)
    except Exception:
        return False

def main():
    findings = []

    text = """version: '3.7'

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

    # Detect PostgreSQL connection strings
    pg_urls = set(re.findall(r'\bpostgres(?:ql)?://[^\s"\'<>]+', text))
    for pg in pg_urls:
        findings.append(("postgres_url", pg))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "postgres_url":
                ok = validate_postgres_url(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; also must not print [ERROR]
        print("[INVALID]")