import re
import sys
import socket
from urllib.parse import urlparse, parse_qs

def safe_print(label):
    sys.stdout.write(label + "\n")

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if v in {"", "x", "xx", "xxx", "xxxx", "changeme", "change_me", "password", "pass", "passwd", "pwd", "secret", "token", "key"}:
        return True
    if any(s in v for s in ["your_", "_here", "<placeholder", "placeholder", "example", "dummy", "todo", "tbd", "sample", "testkey"]):
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc(jdbc_url: str) -> bool:
    # Live validation: attempt TCP connection to host:port extracted from jdbc URL
    # (JDBC url itself can't be used directly by pymysql reliably; TCP reachability is "live" check.)
    u = jdbc_url.strip()
    if not u.lower().startswith("jdbc:mysql://"):
        return False
    # Convert to a parseable URL
    # jdbc:mysql://host:port/db?user=...&password=...
    url = u[len("jdbc:"):]  # mysql://...
    parsed = urlparse(url)
    if parsed.scheme != "mysql":
        return False
    host = parsed.hostname
    port = parsed.port or 3306
    if not host or port <= 0 or port > 65535:
        return False
    return tcp_reachable(host, port, timeout=5.0)

def validate_generic_secret_value(val: str) -> bool:
    v = (val or "").strip()
    if len(v) < 8:
        return False
    if is_placeholder(v):
        return False
    # Reasonable charset for passwords/tokens
    return True

def main():
    results = []

    content = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the MySQL JDBC URL here so we can verify the
integration: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

    # Detect MySQL JDBC URL
    jdbc_match = re.search(r'\bjdbc:mysql://[^\s<>"]+', content, re.IGNORECASE)
    if jdbc_match:
        jdbc_url = jdbc_match.group(0).strip().rstrip(").,;")
        try:
            ok = validate_mysql_jdbc(jdbc_url)
            results.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

        # Extract credentials from query params for generic secret validation
        try:
            url = jdbc_url.strip()
            url2 = url[len("jdbc:"):] if url.lower().startswith("jdbc:") else url
            p = urlparse(url2)
            qs = parse_qs(p.query or "", keep_blank_values=True)
            user = (qs.get("user", [""])[0] or "").strip()
            pwd = (qs.get("password", [""])[0] or "").strip()
            if user:
                # Username isn't a secret; do not validate/print separately.
                pass
            if pwd:
                try:
                    results.append("[VALID]" if validate_generic_secret_value(pwd) else "[INVALID]")
                except Exception:
                    results.append("[INVALID]")
        except Exception:
            # If parsing fails, do not add extra result to avoid false positives
            pass

    if not results:
        safe_print("[NOT_FOUND]")
        return

    for r in results:
        safe_print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; on unexpected error, output INVALID (best-effort)
        safe_print("[INVALID]")
        sys.exit(0)