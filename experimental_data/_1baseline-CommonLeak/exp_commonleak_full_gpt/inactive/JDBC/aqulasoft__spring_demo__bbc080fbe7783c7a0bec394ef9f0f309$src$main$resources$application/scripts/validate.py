import re
import sys
from urllib.parse import urlparse

import socket

try:
    import psycopg2
except Exception:
    psycopg2 = None


CONTENT = r"""# Database Properties
spring.datasource.username=debug_team
spring.datasource.password=maiforever

# Hibernate Properties
# The SQL dialect makes Hibernate generate better SQL for the chosen database
spring.jpa.properties.hibernate.dialect=org.hibernate.dialect.PostgreSQL92Dialect

# Hibernate ddl auto (create, create-drop, validate, update)
spring.jpa.hibernate.ddl-auto=update
spring.datasource.url=postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
spring.h2.console.enabled=true
"""


PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "todo", "xxx",
    "<placeholder>", "placeholder", "example", "test", "dummy", "sample"
}


def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "password" in v or "secret" in v):
        return True
    return False


def validate_generic_secret(val: str) -> bool:
    if is_placeholder(val):
        return False
    if len(val.strip()) < 8:
        return False
    return True


def validate_postgres_conn(uri: str, timeout: float = 5.0) -> bool:
    if psycopg2 is None:
        return False
    parsed = urlparse(uri)
    if parsed.scheme not in ("postgres", "postgresql"):
        return False
    host = parsed.hostname
    port = parsed.port or 5432
    dbname = (parsed.path or "").lstrip("/") or "postgres"
    user = parsed.username
    password = parsed.password
    if not host or not user or password is None:
        return False

    try:
        conn = psycopg2.connect(
            host=host,
            port=port,
            dbname=dbname,
            user=user,
            password=password,
            connect_timeout=int(timeout),
            sslmode="prefer",
        )
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            row = cur.fetchone()
            cur.close()
            return row is not None and row[0] == 1
        finally:
            conn.close()
    except Exception:
        return False


def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def extract_properties(text: str):
    props = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" in line:
            k, v = line.split("=", 1)
            props[k.strip()] = v.strip()
    return props


def main():
    found_any = False
    outputs = []

    try:
        props = extract_properties(CONTENT)

        # Generic secrets from properties
        for k, v in props.items():
            lk = k.lower()
            if any(x in lk for x in ["password", "passwd", "pwd", "secret", "token", "key", "passphrase", "credential", "api_key", "apikey", "auth"]):
                found_any = True
                try:
                    outputs.append("[VALID]" if validate_generic_secret(v) else "[INVALID]")
                except Exception:
                    outputs.append("[INVALID]")

        # Validate DB connection string if present
        db_url = props.get("spring.datasource.url")
        if db_url:
            found_any = True
            try:
                # Prefer real DB validation; if driver missing, mark invalid
                ok = validate_postgres_conn(db_url, timeout=5.0)
                if ok:
                    outputs.append("[VALID]")
                else:
                    # If cannot auth/connect, INVALID; do not attempt to distinguish further.
                    outputs.append("[INVALID]")
            except Exception:
                outputs.append("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
            return

        for line in outputs:
            sys.stdout.write(line + "\n")

    except Exception:
        # Must not crash; if something unexpected happens, under-report as INVALID if anything was found,
        # otherwise NOT_FOUND.
        if found_any:
            sys.stdout.write("[INVALID]\n")
        else:
            sys.stdout.write("[NOT_FOUND]\n")


if __name__ == "__main__":
    main()