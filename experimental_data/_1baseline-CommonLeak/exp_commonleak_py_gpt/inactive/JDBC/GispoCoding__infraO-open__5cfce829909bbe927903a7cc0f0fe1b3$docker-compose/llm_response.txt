import re
import socket
from urllib.parse import urlparse, unquote

try:
    import psycopg2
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

PLACEHOLDER_RE = re.compile(
    r"^(?:x+|xx+|xxx+|changeme|change_me|your[_-]?(?:api[_-]?key|token|password|secret|key)|"
    r"todo|tbd|placeholder|example|sample|test|dummy|null|none|<.*?>|\$\{.*\})$",
    re.IGNORECASE
)

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'")
    if not v:
        return True
    if PLACEHOLDER_RE.match(v):
        return True
    if v.lower() in {"password", "secret", "token", "apikey", "api_key", "key"}:
        return True
    return False

def validate_postgres_url(url: str) -> str:
    try:
        p = urlparse(url)
        if p.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        host = p.hostname
        port = p.port or 5432
        dbname = (p.path or "").lstrip("/") or None
        user = unquote(p.username or "")
        password = unquote(p.password or "")

        if not host or not user or password is None or password == "":
            return "[INVALID]"

        # Live validation: attempt to connect and run SELECT 1
        if psycopg2 is None:
            # Can't truly validate; treat as invalid to avoid false positives
            return "[INVALID]"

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
                cur.execute("SELECT 1")
                cur.fetchone()
            return "[VALID]"
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return "[INVALID]"

def validate_generic_secret_value(val: str) -> str:
    try:
        v = val.strip().strip('"').strip("'")
        if is_placeholder(v):
            return "[INVALID]"
        if len(v) < 8:
            return "[INVALID]"
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    results = []

    # Detect concrete DB URL in file
    pg_urls = set(re.findall(r"\bpostgres(?:ql)?://[^\s'\"<>]+", FILE_TEXT))
    for u in sorted(pg_urls):
        results.append(validate_postgres_url(u))

    # Detect env var assignments that look like secrets with concrete values (not ${VAR})
    # (None in this file besides ${...}, but kept for completeness)
    for m in re.finditer(r"(?mi)^\s*-\s*([A-Z0-9_]*(?:PASS(?:WORD)?|SECRET|TOKEN|KEY)[A-Z0-9_]*)\s*=\s*(.+?)\s*$", FILE_TEXT):
        val = m.group(2).strip()
        if val.startswith("${") and val.endswith("}"):
            continue
        if val.startswith('"') and val.endswith('"'):
            val = val[1:-1]
        if val.startswith("'") and val.endswith("'"):
            val = val[1:-1]
        results.append(validate_generic_secret_value(val))

    if not results:
        print("[NOT_FOUND]")
        return

    for r in results:
        if r not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
            r = "[INVALID]"
        print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID to keep exit code 0
        print("[INVALID]")