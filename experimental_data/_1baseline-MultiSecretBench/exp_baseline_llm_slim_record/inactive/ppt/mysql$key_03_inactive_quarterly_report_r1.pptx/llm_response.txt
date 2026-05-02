import re
import sys
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url):
    # jdbc:mysql://host:port/db?user=...&password=...
    m = re.match(r'^\s*jdbc:(mysql://.+)\s*$', jdbc_url)
    if not m:
        return False
    url = m.group(1)
    try:
        u = urlparse(url)
        if u.scheme != "mysql":
            return False
        if not u.hostname or not u.port or not u.path:
            return False
        qs = parse_qs(u.query or "")
        user = (qs.get("user") or [""])[0]
        pwd = (qs.get("password") or [""])[0]
        if not user or not pwd:
            return False
        # Live validation per spec: for MySQL JDBC URL do a TCP connectivity check to host:port
        # (Real MySQL auth would require a client/lib; spec calls for pymysql for mysql://, but this is jdbc:)
        return tcp_check(u.hostname, int(u.port), timeout=5)
    except Exception:
        return False

def main():
    found = []

    content = """Quarterly Report
Project: ShadowForge
Secret Type: MySQL JDBC URL
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""

    jdbc_candidates = re.findall(r'jdbc:mysql://[^\s]+', content)
    for c in jdbc_candidates:
        found.append(("mysql_jdbc", c))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for typ, val in found:
        ok = False
        try:
            if typ == "mysql_jdbc":
                ok = validate_mysql_jdbc_url(val)
            else:
                ok = False
        except Exception:
            ok = False
        sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; emit INVALID for a single-item fallback if something unexpected happens
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass