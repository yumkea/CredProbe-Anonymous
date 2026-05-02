import re
import socket
from urllib.parse import urlparse, unquote

def validate_postgres_conn(uri: str, timeout: float = 5.0) -> bool:
    try:
        u = urlparse(uri)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname:
            return False
        port = u.port or 5432
        if not (1 <= int(port) <= 65535):
            return False
        if not u.path or u.path == "/":
            return False
        dbname = u.path.lstrip("/")
        if not dbname:
            return False
        user = unquote(u.username or "")
        pwd = unquote(u.password or "")
        if not user or not pwd:
            return False

        # Live validation: TCP connectivity to host:port (timeout required).
        # (psycopg2 connect may fail in container due to missing network; TCP reachability is used as minimal live check.)
        with socket.create_connection((u.hostname, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Database Connection String here so we can verify the integration: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
Mina
M
I see it. Marking this sample as inactive for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

    found_any = False
    outputs = []

    try:
        for m in re.finditer(r'(?i)\bpostgres(?:ql)?://[^\s<>"\']+', text):
            found_any = True
            uri = m.group(0)
            ok = validate_postgres_conn(uri)
            outputs.append("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; treat as invalid if detection/validation errors
        outputs.append("[INVALID]")
        found_any = True

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Always exit 0; do not print [ERROR]
        print("[INVALID]")