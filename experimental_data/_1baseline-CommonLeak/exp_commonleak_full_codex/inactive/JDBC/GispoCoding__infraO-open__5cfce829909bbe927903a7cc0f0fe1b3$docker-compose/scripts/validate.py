import re
import socket
from urllib.parse import urlparse

def validate_postgres_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.username or p.password is None or not p.path or p.path == "/":
            return False
        port = p.port or 5432
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
        finally:
            s.close()
        return True
    except Exception:
        return False

def is_placeholder(v):
    x = (v or "").strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "${postgres_password}", "${infrao_db}", "${infrao_admin}", "${infrao_admin_password}"
    }
    if x in placeholders:
        return True
    if x.startswith("${") and x.endswith("}"):
        return True
    return False

def validate_generic_secret(value):
    if not value or is_placeholder(value):
        return False
    return len(value.strip()) >= 8

if __name__ == "__main__":
    results = []
    try:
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
      - FLYWAY_URL=postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
    volumes:
      - ./db/migrations:/flyway/sql
      - ./db/flyway.conf:/flyway/conf/flyway.conf
    command: migrate
"""

        # Database URL detection (PostgreSQL)
        db_urls = re.findall(r'postgres(?:ql)?://[^\s\'"]+', content, flags=re.IGNORECASE)
        for u in db_urls:
            results.append("[VALID]" if validate_postgres_url(u) else "[INVALID]")

        # Generic secrets from key=value lines in environment list
        kv_pairs = re.findall(r'-\s*([A-Za-z0-9_]+)\s*=\s*([^\n]+)', content)
        secret_keys = ("password", "passwd", "pwd", "secret", "token", "key", "passphrase", "credential", "api_key", "apikey", "auth")
        for k, v in kv_pairs:
            kl = k.lower()
            if any(s in kl for s in secret_keys):
                val = v.strip().strip('"').strip("'")
                results.append("[VALID]" if validate_generic_secret(val) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")