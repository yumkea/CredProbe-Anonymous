import re
import sys
import socket
from urllib.parse import urlparse, parse_qs, unquote

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url):
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    try:
        u = urlparse(jdbc_url[len("jdbc:"):])
        if u.scheme != "mysql":
            return False
        host = u.hostname
        port = u.port or 3306
        if not host or not (1 <= int(port) <= 65535):
            return False

        qs = parse_qs(u.query)
        user = qs.get("user", [""])[0]
        pwd = qs.get("password", [""])[0]
        user = unquote(user)
        pwd = unquote(pwd)

        if not user or not pwd:
            return False

        # Live validation allowed for DB creds; but without DB library import requirements here,
        # validate connectivity to host:port as minimal live check.
        return tcp_check(host, int(port), timeout=5)
    except Exception:
        return False

def main():
    text = """Quarterly Report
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

    m = re.search(r'Credential:\s*(jdbc:mysql://[^\s]+)', text, re.IGNORECASE)
    if m:
        found.append(("mysql_jdbc", m.group(1).strip()))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        try:
            if kind == "mysql_jdbc":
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
        # Must not crash; no [ERROR] output
        print("[INVALID]")
        sys.exit(0)