import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(uri, timeout=5):
    try:
        import psycopg2
        conn = psycopg2.connect(uri, connect_timeout=timeout)
        cur = conn.cursor()
        cur.execute("SELECT 1")
        cur.fetchone()
        cur.close()
        conn.close()
        return True
    except Exception:
        return False

def validate_email(s):
    return re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", s or "") is not None

def validate_generic_secret(val):
    if not val or len(val.strip()) < 8:
        return False
    low = val.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo",
        "<placeholder>", "example", "test", "dummy", "null", "none"
    }
    if low in placeholders:
        return False
    return True

def validate_host_port_connectivity(host, port, timeout=5):
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    findings = []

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

    pg_matches = re.findall(r'postgres(?:ql)?://[^\s\'"]+', content, flags=re.IGNORECASE)
    for uri in pg_matches:
        findings.append(("postgres", uri))

    env_secret_match = re.findall(r'(?i)\b([A-Z0-9_]*(?:PASSWORD|PASSWD|PWD|SECRET|TOKEN|KEY|PASSPHRASE|CREDENTIAL|API_KEY|APIKEY|AUTH)[A-Z0-9_]*)=([^\s\'"]+)', content)
    for k, v in env_secret_match:
        if k.upper() == "AIRFLOW_DATABASE_URL":
            continue
        findings.append(("generic", v))

    if not findings:
        print("[NOT_FOUND]")
        return

    for typ, val in findings:
        try:
            if typ == "postgres":
                parsed = urlparse(val)
                host = parsed.hostname
                port = parsed.port or 5432
                if not host:
                    print("[INVALID]")
                    continue
                tcp_ok = validate_host_port_connectivity(host, port, timeout=5)
                if not tcp_ok:
                    print("[INVALID]")
                    continue
                ok = validate_postgres_conn(val, timeout=5)
                print("[VALID]" if ok else "[INVALID]")
            elif typ == "generic":
                print("[VALID]" if validate_generic_secret(val) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")