import re
import sys
import socket
from urllib.parse import urlparse, parse_qs

def tcp_connect(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url):
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    url = jdbc_url[len("jdbc:"):]
    p = urlparse(url)
    if p.scheme != "mysql" or not p.hostname or not p.port:
        return False
    qs = parse_qs(p.query or "")
    user = (qs.get("user", [""])[0] or "").strip()
    password = (qs.get("password", [""])[0] or "").strip()
    if not user or not password:
        return False
    # Live-ish validation per spec: TCP port reachability check only (no mysql client lib allowed by spec list)
    return tcp_connect(p.hostname, int(p.port), timeout=5)

def main():
    text = r"""Architecture Review
Project: ShadowForge
Secret Type: MySQL JDBC URL
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
    found = []

    m = re.search(r"Credential:\s*(jdbc:mysql://[^\s]+)", text)
    if m:
        found.append(("mysql_jdbc", m.group(1).strip()))

    if not found:
        print("[NOT_FOUND]")
        return

    for typ, val in found:
        try:
            if typ == "mysql_jdbc":
                ok = validate_mysql_jdbc_url(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)
    sys.exit(0)