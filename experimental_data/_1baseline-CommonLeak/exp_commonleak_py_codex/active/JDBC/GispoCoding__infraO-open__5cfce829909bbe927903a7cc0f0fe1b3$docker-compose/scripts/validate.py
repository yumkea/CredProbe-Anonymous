import re
import socket
from urllib.parse import urlparse

def validate_postgres_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.path or p.path == "/":
            return False
        if p.username is None or p.password is None:
            return False
        port = p.port if p.port else 5432
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
            s.close()
            return True
        except Exception:
            s.close()
            return False
    except Exception:
        return False

def is_placeholder(v):
    low = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "password", "your_password", "your_api_key_here"
    }
    return low in placeholders or low.startswith("${") and low.endswith("}")

def main():
    findings = []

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

    # Detect concrete PostgreSQL URL
    for m in re.finditer(r'postgres(?:ql)?://[^\s\'"]+', text):
        findings.append(("postgres_url", m.group(0).strip()))

    # Detect generic secret-like assignments with explicit non-empty values
    for m in re.finditer(r'(?im)(?:^|\s)-?\s*([A-Z0-9_]*(?:PASSWORD|PASSWD|PWD|SECRET|TOKEN|KEY|PASSPHRASE|CREDENTIAL|API_KEY|APIKEY|AUTH)[A-Z0-9_]*)\s*=\s*([^\n]+)', text):
        k = m.group(1).strip()
        v = m.group(2).strip().strip('"').strip("'")
        findings.append(("generic_secret", (k, v)))

    if not findings:
        print("[NOT_FOUND]")
        return

    for typ, val in findings:
        try:
            if typ == "postgres_url":
                print("[VALID]" if validate_postgres_url(val) else "[INVALID]")
            elif typ == "generic_secret":
                _, v = val
                if is_placeholder(v) or len(v) < 8:
                    print("[INVALID]")
                else:
                    print("[VALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")