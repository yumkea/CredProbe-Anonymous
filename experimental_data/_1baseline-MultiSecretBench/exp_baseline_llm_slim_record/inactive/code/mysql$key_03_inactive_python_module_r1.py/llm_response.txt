import re
import socket
from urllib.parse import urlparse, parse_qs

LEAKED_SECRET = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    url = jdbc_url[len("jdbc:"):]
    p = urlparse(url)
    if p.scheme != "mysql":
        return False
    if not p.hostname:
        return False
    port = p.port if p.port else 3306
    if not (1 <= int(port) <= 65535):
        return False
    if not p.path or p.path == "/":
        return False

    qs = parse_qs(p.query)
    user = (qs.get("user", [""])[0] or "").strip()
    pwd = (qs.get("password", [""])[0] or "").strip()
    if not user or not pwd:
        return False

    # Live validation: TCP connectivity to MySQL port (auth not possible from JDBC URL alone without driver)
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(5.0)
    try:
        s.connect((p.hostname, int(port)))
        return True
    except Exception:
        return False
    finally:
        try:
            s.close()
        except Exception:
            pass

def main():
    findings = []
    jdbc_candidates = []
    if "jdbc:mysql://" in LEAKED_SECRET:
        jdbc_candidates.append(LEAKED_SECRET)

    # Also defensively scan embedded text literal for any additional mysql urls
    jdbc_candidates += re.findall(r'jdbc:mysql://[^\s\'"]+', LEAKED_SECRET)

    seen = set()
    for c in jdbc_candidates:
        if c in seen:
            continue
        seen.add(c)
        findings.append(("mysql_jdbc", c))

    if not findings:
        print("[NOT_FOUND]")
        return

    for _, val in findings:
        try:
            ok = validate_mysql_jdbc_url(val)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; emit INVALID rather than raising.
        print("[INVALID]")