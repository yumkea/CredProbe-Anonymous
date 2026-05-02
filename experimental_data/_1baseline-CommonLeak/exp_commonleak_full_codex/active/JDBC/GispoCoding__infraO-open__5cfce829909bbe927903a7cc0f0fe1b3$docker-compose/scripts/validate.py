import re
import socket
from urllib.parse import urlparse

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "${postgres_password}", "${infrao_db}", "${infrao_admin}", "${infrao_admin_password}"
    }
    return s in placeholders or s.startswith("${") and s.endswith("}")

def validate_postgres_conn(conn_str, timeout=5):
    try:
        import psycopg2
    except Exception:
        return False
    try:
        conn = psycopg2.connect(conn_str, connect_timeout=timeout)
        cur = conn.cursor()
        cur.execute("SELECT 1")
        cur.fetchone()
        cur.close()
        conn.close()
        return True
    except Exception:
        return False

def validate_generic_secret(value):
    if not value or is_placeholder(value):
        return False
    return len(value.strip()) >= 8

def validate_sql_tcp(host, port, timeout=5):
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    results = []

    content = """version: "3.7"

volumes:
  postgis-data:

services:
  db:
    build:
      context: ./docker/postgis
    image: postgis
    volumes:
      - postgis-data:/var/lib/postgresql
      - ./docker/init_db:/docker-entrypoint-initdb.d
    environment:
      - POSTGRES_PASSWORD=${POSTGRES_PASSWORD}
      - INFRAO_DB=${INFRAO_DB}
      - INFRAO_ADMIN=${INFRAO_ADMIN}
      - INFRAO_ADMIN_PASSWORD=${INFRAO_ADMIN_PASSWORD}
    ports:
      - 5434:5432
  flyway:
    image: flyway/flyway
    depends_on:
      - db
    profiles: ["dev"]
    environment:
      - FLYWAY_USER=${INFRAO_ADMIN}
      - FLYWAY_PASSWORD=${INFRAO_ADMIN_PASSWORD}
      - FLYWAY_URL=postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
    volumes:
      - ./db/migrations:/flyway/sql
      - ./db/flyway.conf:/flyway/conf/flyway.conf
    command: migrate
"""

    # Detect and validate DB connection strings
    pg_matches = re.findall(r'postgres(?:ql)?://[^\s\'"]+', content, flags=re.IGNORECASE)
    for conn_str in pg_matches:
        ok = validate_postgres_conn(conn_str, timeout=5)
        results.append("[VALID]" if ok else "[INVALID]")

    # Detect generic secret assignments (only explicit non-empty values)
    env_kv = re.findall(r'([A-Za-z_][A-Za-z0-9_]*)=([^\n]+)', content)
    secret_key_re = re.compile(r'(password|passwd|pwd|secret|token|key|passphrase|credential|api_key|apikey|auth)', re.IGNORECASE)
    for k, v in env_kv:
        if secret_key_re.search(k):
            val = v.strip()
            if val:
                ok = validate_generic_secret(val)
                results.append("[VALID]" if ok else "[INVALID]")

    # Also parse URI-embedded basic auth in db URL as secret presence
    for conn_str in pg_matches:
        try:
            p = urlparse(conn_str)
            if p.username is not None and p.password is not None:
                up_ok = validate_generic_secret(p.username) and validate_generic_secret(p.password)
                # For actual usability, prefer DB connection result if already attempted
                if validate_sql_tcp(p.hostname, p.port or 5432, timeout=5):
                    results.append("[VALID]" if up_ok else "[INVALID]")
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