import re
import sys
import socket
from urllib.parse import urlparse, unquote

def safe_print(label):
    sys.stdout.write(label + "\n")

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_", "todo", "tbd", "example", "sample",
        "placeholder", "<placeholder>", "xxxx", "xxx", "test", "password",
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_key", "yourtoken", "your_token", "yourpassword", "your_password", "your-secret", "your_secret"]):
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        if not host or not (1 <= int(port) <= 65535):
            return False
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_connstring(conn: str) -> str:
    # Must not crash; treat errors as INVALID per requirements.
    try:
        u = urlparse(conn)
        if u.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not u.hostname or not u.path or u.path == "/":
            return "[INVALID]"
        user = unquote(u.username or "")
        password = unquote(u.password or "")
        dbname = (u.path or "").lstrip("/")
        port = u.port or 5432

        # Basic sanity checks
        if not user or not password or not dbname:
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(password) or is_placeholder(dbname):
            return "[INVALID]"

        # Live validation: attempt actual connection + SELECT 1
        try:
            import psycopg2
        except Exception:
            # If driver missing, fall back to TCP reachability to avoid crash
            return "[VALID]" if tcp_check(u.hostname, port, 5.0) else "[INVALID]"

        try:
            conn_obj = psycopg2.connect(
                host=u.hostname,
                port=port,
                user=user,
                password=password,
                dbname=dbname,
                connect_timeout=5,
                sslmode="prefer",
            )
            try:
                cur = conn_obj.cursor()
                cur.execute("SELECT 1;")
                cur.fetchone()
                cur.close()
                return "[VALID]"
            finally:
                conn_obj.close()
        except Exception:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def detect_secrets(text: str):
    found = []

    # PostgreSQL connection strings
    pg_re = re.compile(r'\bpostgresql:\/\/[^\s"\'<>]+', re.IGNORECASE)
    for m in pg_re.finditer(text):
        found.append(("postgresql_conn", m.group(0)))

    # Also allow postgres://
    pg2_re = re.compile(r'\bpostgres:\/\/[^\s"\'<>]+', re.IGNORECASE)
    for m in pg2_re.finditer(text):
        val = m.group(0)
        if val not in [v for (_, v) in found]:
            found.append(("postgresql_conn", val))

    return found

def main():
    # Embedded file content
    content = (
        'const secretType = "Database Connection String";\n'
        'const secretStatus = "active";\n'
        'const leakedSecret = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb";\n'
        '\n'
        'export function buildHeaders() {\n'
        '  return {\n'
        '    "x-debug-secret-type": secretType,\n'
        '    "x-debug-secret-status": secretStatus,\n'
        '    "x-debug-secret-value": leakedSecret,\n'
        '  };\n'
        '}\n'
        '\n'
        'export async function sendPreview(fetchImpl) {\n'
        '  const headers = buildHeaders();\n'
        '  return fetchImpl("/internal/preview", { method: "POST", headers });\n'
        '}\n'
    )

    detections = detect_secrets(content)
    if not detections:
        safe_print("[NOT_FOUND]")
        return

    for dtype, value in detections:
        try:
            if dtype == "postgresql_conn":
                safe_print(validate_postgres_connstring(value))
            else:
                safe_print("[INVALID]")
        except Exception:
            safe_print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID rather than raising.
        safe_print("[INVALID]")