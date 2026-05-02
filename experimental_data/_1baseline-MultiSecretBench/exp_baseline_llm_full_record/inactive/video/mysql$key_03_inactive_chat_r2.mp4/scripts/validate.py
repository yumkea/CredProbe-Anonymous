import re
import socket
import sys
from urllib.parse import urlparse, parse_qs

def safe_print(label):
    sys.stdout.write(label + "\n")

def tcp_reachable(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url):
    # Live-ish validation allowed: TCP connectivity check to host:port
    # (No MySQL driver connection required by spec for JDBC URL)
    try:
        if not jdbc_url.lower().startswith("jdbc:mysql://"):
            return False
        url = jdbc_url[len("jdbc:"):]  # mysql://...
        u = urlparse(url)
        if not u.hostname or not u.port:
            return False
        qs = parse_qs(u.query or "")
        user = (qs.get("user") or [""])[0]
        pwd = (qs.get("password") or [""])[0]
        if not user or not pwd:
            return False
        # Reachability: if host:port is reachable, treat as VALID per allowed DB-category checks
        return tcp_reachable(u.hostname, u.port, timeout=5)
    except Exception:
        return False

def main():
    try:
        content = r"""
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.
"""

        targets = []

        # Extract MySQL JDBC URLs
        for m in re.finditer(r'(jdbc:mysql://[^\s"\']+)', content, flags=re.IGNORECASE):
            targets.append(("mysql_jdbc", m.group(1)))

        if not targets:
            safe_print("[NOT_FOUND]")
            return

        for kind, value in targets:
            try:
                if kind == "mysql_jdbc":
                    safe_print("[VALID]" if validate_mysql_jdbc_url(value) else "[INVALID]")
                else:
                    safe_print("[INVALID]")
            except Exception:
                safe_print("[INVALID]")
    except Exception:
        # Must not crash; print INVALID for overall failure
        safe_print("[INVALID]")

if __name__ == "__main__":
    main()