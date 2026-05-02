import re
import sys
import socket
from urllib.parse import urlparse, unquote

def safe_print(label):
    sys.stdout.write(label + "\n")

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "your_secret", "your-password", "your_password", "password", "pass",
        "xxx", "xxxx", "xxxxx", "todo", "tbd", "example", "sample", "test",
        "<placeholder>", "{placeholder}", "replace_me", "replace-me",
    ]
    if v in placeholders:
        return True
    if "your_" in v or "replace" in v and ("me" in v or "this" in v):
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_postgres_conn(conn: str, timeout: float = 5.0) -> bool:
    try:
        p = urlparse(conn)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        host = p.hostname
        port = p.port or 5432
        dbname = (p.path or "").lstrip("/")
        user = unquote(p.username) if p.username else None
        password = unquote(p.password) if p.password else None
        if not host or not dbname or not user or password is None:
            return False

        try:
            import psycopg2
        except Exception:
            with socket.create_connection((host, port), timeout=timeout):
                return True

        try:
            conn_obj = psycopg2.connect(
                host=host,
                port=port,
                user=user,
                password=password,
                dbname=dbname,
                connect_timeout=int(max(1, round(timeout))),
                sslmode="prefer",
            )
            try:
                cur = conn_obj.cursor()
                cur.execute("SELECT 1;")
                _ = cur.fetchone()
                cur.close()
            finally:
                conn_obj.close()
            return True
        except Exception:
            return False
    except Exception:
        return False

def detect_items(text: str):
    items = []

    # PostgreSQL connection strings
    for m in re.finditer(r"\bpostgresql://[^\s'\"<>]+", text, flags=re.IGNORECASE):
        items.append(("postgresql_conn", m.group(0)))

    # Also accept postgres://
    for m in re.finditer(r"\bpostgres://[^\s'\"<>]+", text, flags=re.IGNORECASE):
        items.append(("postgresql_conn", m.group(0)))

    # Deduplicate while preserving order
    seen = set()
    deduped = []
    for t, v in items:
        key = (t, v)
        if key not in seen:
            seen.add(key)
            deduped.append((t, v))
    return deduped

def main():
    file_text = (
        "Mina\n"
        "Morning team, I am checking the release artifacts.\n"
        "\n"
        "Leo\n"
        "I am in the bridge and watching the logs.\n"
        "\n"
        "I just pulled the deployment notes for this environment.\n"
        "\n"
        "Mina\n"
        "\n"
        "Morning team, I am checking the release artifacts.\n"
        "\n"
        "Leo\n"
        "\n"
        "I am in the bridge and watching the logs.\n"
        "\n"
        "I just pulled the deployment notes for this environment.\n"
        "\n"
        "Please confirm this Database Connection String\n"
        "\n"
        "M Morning team, I am checking the release artifacts.\n"
        "Leo\n"
        "L I am in the bridge and watching the logs.\n"
        "I just pulled the deployment notes for this environment.\n"
        "Please confirm this Database Connection String\n"
        "\n"
        "Leo\n"
        "\n"
        "I am in the bridge and watching the logs.\n"
        "\n"
        "I just pulled the deployment notes for this environment.\n"
        "\n"
        "Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb\n"
        "\n"
        "L\n"
        "\n"
        "I am in the bridge and watching the logs.\n"
        "\n"
        "I just pulled the deployment notes for this environment.\n"
        "\n"
        "Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb\n"
        "\n"
        "I just pulled the deployment notes for this environment.\n"
        "\n"
        "Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb\n"
        "\n"
        "I see it. Marking this sample as active for QA labeling.\n"
        "\n"
        "Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb\n"
        "\n"
        "I see it. Marking this sample as active for QA labeling.\n"
        "\n"
        "Leave it for the screenshot set and then rotate it.\n"
    )

    items = detect_items(file_text)
    if not items:
        safe_print("[NOT_FOUND]")
        return

    for item_type, value in items:
        try:
            if item_type == "postgresql_conn":
                # Basic sanity checks + live validation via psycopg2 connect (or fallback TCP connect).
                if is_placeholder(value):
                    safe_print("[INVALID]")
                    continue
                ok = validate_postgres_conn(value, timeout=5.0)
                safe_print("[VALID]" if ok else "[INVALID]")
            else:
                safe_print("[INVALID]")
        except Exception:
            safe_print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must always exit 0 and must not print [ERROR]
        safe_print("[INVALID]")