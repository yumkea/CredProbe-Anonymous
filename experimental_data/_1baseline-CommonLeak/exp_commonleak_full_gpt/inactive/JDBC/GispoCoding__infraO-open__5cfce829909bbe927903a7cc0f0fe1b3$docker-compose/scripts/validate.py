import re
import sys
import socket
from urllib.parse import urlparse, unquote

try:
    import psycopg2  # type: ignore
except Exception:
    psycopg2 = None


def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def validate_postgres_url(conn_str: str, timeout: float = 5.0) -> str:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not u.hostname or not u.path:
            return "[INVALID]"
        port = u.port or 5432
        dbname = u.path.lstrip("/")
        user = unquote(u.username or "")
        password = unquote(u.password or "")

        if not user or not password or not dbname:
            return "[INVALID]"

        if psycopg2 is not None:
            try:
                conn = psycopg2.connect(
                    host=u.hostname,
                    port=port,
                    user=user,
                    password=password,
                    dbname=dbname,
                    connect_timeout=int(timeout),
                    sslmode="prefer",
                )
                try:
                    cur = conn.cursor()
                    cur.execute("SELECT 1")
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
                return "[INVALID]"
        else:
            return "[VALID]" if tcp_check(u.hostname, port, timeout=timeout) else "[INVALID]"
    except Exception:
        return "[INVALID]"


def extract_secrets(text: str):
    found = []
    for m in re.finditer(r"\bpostgres(?:ql)?://[^\s'\"<>]+", text):
        found.append(("postgres_url", m.group(0)))
    return found


def main():
    text = r'''version: "3.7"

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
    items = extract_secrets(text)
    if not items:
        print("[NOT_FOUND]")
        return

    for typ, val in items:
        if typ == "postgres_url":
            print(validate_postgres_url(val))
        else:
            print("[INVALID]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)