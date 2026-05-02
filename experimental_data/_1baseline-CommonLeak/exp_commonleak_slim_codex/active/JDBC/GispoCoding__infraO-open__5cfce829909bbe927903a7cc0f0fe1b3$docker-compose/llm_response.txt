import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "password", "secret", "token", "key", "null", "none"
    }
    if s in placeholders:
        return True
    if s.startswith("${") and s.endswith("}"):
        return True
    return False

def validate_postgres_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.username or p.password is None:
            return False
        if not p.path or p.path == "/":
            return False
        return True
    except Exception:
        return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    results = []

    # Extracted from provided file content
    postgres_url = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"

    # 1) Database secret: PostgreSQL connection string (live-ish validation with TCP reachability + format)
    try:
        if is_placeholder(postgres_url):
            results.append("[INVALID]")
        else:
            ok_format = validate_postgres_url(postgres_url)
            if not ok_format:
                results.append("[INVALID]")
            else:
                parsed = urlparse(postgres_url)
                host = parsed.hostname
                port = parsed.port or 5432
                reachable = tcp_check(host, int(port), timeout=5.0)
                results.append("[VALID]" if reachable else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            if r in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                print(r)
            else:
                print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")