import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc(jdbc_url, timeout=5):
    m = re.match(r'^jdbc:mysql://([^/?#:]+)(?::(\d+))?/([^?]+)\?(.*)$', jdbc_url.strip(), re.IGNORECASE)
    if not m:
        return False
    host = m.group(1)
    port = int(m.group(2)) if m.group(2) else 3306
    query = m.group(4)
    params = parse_qs(query, keep_blank_values=True)
    user = params.get("user", [""])[0]
    password = params.get("password", [""])[0]
    if not host or not user or not password:
        return False
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        s.close()
        return True
    except Exception:
        return False

def main():
    try:
        text = """Quarterly Report
Project: ShadowForge
Secret Type: MySQL JDBC URL
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        found = []
        for line in text.splitlines():
            if "Credential:" in line:
                val = line.split("Credential:", 1)[1].strip()
                if val:
                    found.append(val)

        if not found:
            print("[NOT_FOUND]")
            return

        for cred in found:
            if cred.lower().startswith("jdbc:mysql://"):
                ok = validate_mysql_jdbc(cred, timeout=5)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()