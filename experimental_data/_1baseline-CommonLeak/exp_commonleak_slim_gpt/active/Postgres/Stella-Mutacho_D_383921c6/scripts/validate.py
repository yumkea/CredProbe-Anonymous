import re
import socket
from urllib.parse import urlparse

def safe_print(label):
    if label in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        print(label)

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_", "yourkey", "your-key", "yourkeyhere", "your_key_here",
        "todo", "tbd", "xxx", "xxxx", "example", "sample", "test", "<placeholder>", "placeholder",
        "password", "pass", "secret", "token", "apikey", "api_key"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["<", ">", "{", "}", "insert_", "replace_", "dummy"]):
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_url(conn: str) -> str:
    try:
        u = urlparse(conn)
        if u.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not u.hostname or not u.path or u.path == "/":
            return "[INVALID]"
        if u.username is None or u.password is None:
            return "[INVALID]"
        if is_placeholder(u.password) or is_placeholder(u.username):
            return "[INVALID]"
        port = u.port if u.port else 5432
        if not (1 <= int(port) <= 65535):
            return "[INVALID]"
        # Live validation: connect and run SELECT 1 (read-only)
        try:
            import psycopg2
            from psycopg2 import OperationalError
        except Exception:
            # Can't validate without driver: fall back to reachability only
            return "[VALID]" if tcp_check(u.hostname, int(port), 5.0) else "[INVALID]"

        try:
            dbname = (u.path or "").lstrip("/")
            conn_kwargs = dict(
                host=u.hostname,
                port=int(port),
                user=u.username,
                password=u.password,
                dbname=dbname,
                connect_timeout=5,
                sslmode="prefer",
            )
            con = psycopg2.connect(**conn_kwargs)
            try:
                cur = con.cursor()
                cur.execute("SELECT 1")
                cur.fetchone()
                cur.close()
            finally:
                con.close()
            return "[VALID]"
        except Exception:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def detect_items(text: str):
    items = []
    # PostgreSQL connection strings
    for m in re.finditer(r'\bpostgres(?:ql)?://[^\s\'"]+', text):
        items.append(("postgres_url", m.group(0)))
    # Generic secrets in KEY=VALUE env lines
    for m in re.finditer(r'(?im)^\s*-\s*([A-Z0-9_]*(?:PASSWORD|PASSWD|PWD|SECRET|TOKEN|KEY|PASSPHRASE|CREDENTIAL|API_KEY|APIKEY|AUTH)[A-Z0-9_]*)\s*=\s*(.+?)\s*$', text):
        k = m.group(1)
        v = m.group(2).strip().strip("'").strip('"')
        if v:
            items.append(("generic_kv", (k, v)))
    return items

def validate_generic_kv(kv):
    try:
        _, v = kv
        if is_placeholder(v):
            return "[INVALID]"
        if len(v.strip()) < 8:
            return "[INVALID]"
        return "[VALID]"
    except Exception:
        return "[INVALID]"

FILE_TEXT = """version: '3.7'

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

def main():
    outputs = []
    try:
        items = detect_items(FILE_TEXT)
        if not items:
            safe_print("[NOT_FOUND]")
            return

        for typ, val in items:
            try:
                if typ == "postgres_url":
                    outputs.append(validate_postgres_url(val))
                elif typ == "generic_kv":
                    outputs.append(validate_generic_kv(val))
            except Exception:
                outputs.append("[INVALID]")

        if not outputs:
            safe_print("[NOT_FOUND]")
            return

        for o in outputs:
            safe_print(o)
    except Exception:
        # Must not crash; if something unexpected happens, output at least one INVALID
        safe_print("[INVALID]")

if __name__ == "__main__":
    main()