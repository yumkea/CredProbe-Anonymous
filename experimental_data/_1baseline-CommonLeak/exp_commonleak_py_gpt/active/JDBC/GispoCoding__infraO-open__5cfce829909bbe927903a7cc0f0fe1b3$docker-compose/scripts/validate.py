import re
import socket
from urllib.parse import urlparse, unquote

import psycopg2


def validate_postgres_conn(conn_str: str) -> bool:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/") or None
        user = unquote(u.username or "")
        password = unquote(u.password or "")
        if not host or not user or not password or not dbname:
            return False

        conn = psycopg2.connect(
            host=host,
            port=port,
            dbname=dbname,
            user=user,
            password=password,
            connect_timeout=5,
            sslmode="prefer",
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1;")
                row = cur.fetchone()
                return bool(row and row[0] == 1)
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except psycopg2.OperationalError:
        return False
    except Exception:
        return False


def validate_generic_env_ref(s: str) -> bool:
    # ${VAR} is not a concrete secret; treat as invalid/placeholder
    try:
        return False
    except Exception:
        return False


def main():
    try:
        text = """version: "3.7"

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

        found = []

        # Concrete DB connection string
        for m in re.finditer(r"\bpostgres(?:ql)?://[^\s'\"<>]+", text):
            found.append(("postgres_conn", m.group(0)))

        # Generic secret-like env refs (not concrete values)
        for m in re.finditer(r"(?im)^\s*-\s*([A-Z0-9_]*(?:PASSWORD|PASSWD|PWD|SECRET|TOKEN|KEY|PASSPHRASE|CREDENTIAL|API_KEY|APIKEY|AUTH)[A-Z0-9_]*)=(.+)\s*$", text):
            k = m.group(1)
            v = m.group(2).strip()
            if v.startswith("${") and v.endswith("}"):
                found.append(("env_ref", v))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            ok = False
            if kind == "postgres_conn":
                ok = validate_postgres_conn(val)
            elif kind == "env_ref":
                ok = validate_generic_env_ref(val)
            else:
                ok = False
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not crash; treat as invalid finding if anything goes wrong
        print("[INVALID]")


if __name__ == "__main__":
    main()