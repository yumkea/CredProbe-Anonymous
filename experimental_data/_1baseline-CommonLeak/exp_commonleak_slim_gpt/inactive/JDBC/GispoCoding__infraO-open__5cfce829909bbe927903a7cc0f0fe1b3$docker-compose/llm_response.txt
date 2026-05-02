import re
import socket
from urllib.parse import urlparse, unquote

try:
    import psycopg2  # type: ignore
except Exception:
    psycopg2 = None

FILE_TEXT = r'''version: "3.7"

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
      - FLYWAY_URL=postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
    volumes:
      - ./db/migrations:/flyway/sql
      - ./db/flyway.conf:/flyway/conf/flyway.conf
    command: migrate
'''

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn(conn_str: str, timeout: int = 5) -> bool:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        if not host:
            return False

        # Quick TCP check first to avoid long waits
        if not tcp_reachable(host, int(port), timeout=float(timeout)):
            return False

        if psycopg2 is None:
            return False

        user = unquote(u.username or "")
        pwd = unquote(u.password or "")
        dbname = (u.path or "").lstrip("/") or "postgres"

        conn = psycopg2.connect(
            host=host,
            port=int(port),
            user=user,
            password=pwd,
            dbname=dbname,
            connect_timeout=timeout,
            sslmode="prefer",
        )
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1;")
            cur.fetchone()
            cur.close()
        finally:
            conn.close()
        return True
    except Exception:
        return False

def extract_postgres_urls(text: str):
    # Strict enough for under-reporting: only full URLs with user:pass@host:port/db
    pattern = re.compile(r'\bpostgresql://[^\s\'"]+')
    out = []
    for m in pattern.finditer(text):
        url = m.group(0).strip().rstrip("),;")
        u = urlparse(url)
        if u.scheme != "postgresql":
            continue
        if not (u.username and u.password and u.hostname and (u.path or "").strip("/")):
            continue
        out.append(url)
    return out

def main():
    found = []
    found.extend(extract_postgres_urls(FILE_TEXT))

    if not found:
        print("[NOT_FOUND]")
        return

    for item in found:
        try:
            ok = validate_postgres_conn(item, timeout=5)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must exit 0 and not print [ERROR]
        print("[INVALID]")