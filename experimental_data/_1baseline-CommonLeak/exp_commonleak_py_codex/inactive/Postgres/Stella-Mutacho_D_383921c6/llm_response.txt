import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(uri, timeout=5):
    try:
        import psycopg2
        conn = psycopg2.connect(uri, connect_timeout=timeout)
        cur = conn.cursor()
        cur.execute("SELECT 1")
        _ = cur.fetchone()
        cur.close()
        conn.close()
        return True
    except Exception:
        return False

def validate_generic_secret(value):
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "password", "secret", "apikey", "api_key"
    }
    v = (value or "").strip().lower()
    if not v or v in placeholders:
        return False
    if len(value.strip()) < 8:
        return False
    return True

def detect_targets(text):
    found = []

    m = re.search(r'AIRFLOW_DATABASE_URL\s*=\s*(postgres(?:ql)?://[^\s]+)', text, re.IGNORECASE)
    if m:
        found.append(("postgres", m.group(1)))

    for m2 in re.finditer(r'(?i)\b(password|passwd|pwd|secret|token|key|passphrase|credential|api_key|apikey|auth)\b\s*[:=]\s*["\']?([^\s,"\']+)["\']?', text):
        found.append(("generic", m2.group(2)))

    return found

def main():
    file_content = """version: '3.7'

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

    results = []
    targets = detect_targets(file_content)

    if not targets:
        print("[NOT_FOUND]")
        return

    for ttype, value in targets:
        try:
            if ttype == "postgres":
                ok = validate_postgres_conn(value, timeout=5)
                results.append("[VALID]" if ok else "[INVALID]")
            elif ttype == "generic":
                ok = validate_generic_secret(value)
                results.append("[VALID]" if ok else "[INVALID]")
            else:
                results.append("[INVALID]")
        except Exception:
            results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")