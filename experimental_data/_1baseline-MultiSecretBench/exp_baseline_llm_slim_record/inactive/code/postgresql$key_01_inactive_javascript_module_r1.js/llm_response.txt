import re
import sys
import socket
from urllib.parse import urlparse, unquote

try:
    import psycopg2
except Exception:
    psycopg2 = None


LEAKED_TEXT = """const secretType = "Database Connection String";
const secretStatus = "inactive";
const leakedSecret = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb";

export function buildHeaders() {
  return {
    "x-debug-secret-type": secretType,
    "x-debug-secret-status": secretStatus,
    "x-debug-secret-value": leakedSecret,
  };
}

export async function sendPreview(fetchImpl) {
  const headers = buildHeaders();
  return fetchImpl("/internal/preview", { method: "POST", headers });
}
"""

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
    "todo", "tbd", "fixme", "example", "sample", "test", "xxx", "xxxx", "<placeholder>",
    "password", "pass", "secret", "token", "apikey", "api_key", "key"
}


def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'").lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if "your_" in v and ("key" in v or "token" in v or "password" in v or "secret" in v):
        return True
    if v.startswith("<") and v.endswith(">"):
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False


def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def validate_postgres_conn_string(conn: str) -> bool:
    try:
        u = urlparse(conn)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.port or not u.path or u.path == "/":
            return False
        user = u.username or ""
        pwd = u.password or ""
        dbname = (u.path or "").lstrip("/")
        if not user or not pwd or not dbname:
            return False
        if is_placeholder(user) or is_placeholder(pwd) or is_placeholder(dbname):
            return False

        host = u.hostname
        port = int(u.port)

        if not tcp_reachable(host, port, timeout=5.0):
            return False

        if psycopg2 is None:
            return False

        conn_obj = None
        try:
            conn_obj = psycopg2.connect(
                host=host,
                port=port,
                user=unquote(user),
                password=unquote(pwd),
                dbname=unquote(dbname),
                connect_timeout=5,
                sslmode="prefer",
            )
            conn_obj.set_session(readonly=True, autocommit=True)
            cur = conn_obj.cursor()
            cur.execute("SELECT 1;")
            row = cur.fetchone()
            cur.close()
            return row is not None and row[0] == 1
        finally:
            try:
                if conn_obj is not None:
                    conn_obj.close()
            except Exception:
                pass
    except Exception:
        return False


def extract_postgres_urls(text: str):
    # Conservative: only match clear postgresql://... patterns up to quotes/whitespace
    pat = re.compile(r"(postgres(?:ql)?://[^\s\"\'<>]+)")
    return list(dict.fromkeys(pat.findall(text)))


def main():
    found = []

    pg_urls = extract_postgres_urls(LEAKED_TEXT)
    for url in pg_urls:
        found.append(("postgres", url))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in found:
        try:
            if kind == "postgres":
                ok = validate_postgres_conn_string(value)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; do not print [ERROR]
        sys.stdout.write("[INVALID]\n")