import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mongodb_connection_string(conn_str):
    try:
        if not conn_str.startswith(("mongodb://", "mongodb+srv://")):
            return False
        parsed = urlparse(conn_str)
        if not parsed.scheme or not parsed.hostname:
            return False
        if parsed.scheme == "mongodb://":
            if parsed.port is None:
                return False
            if not (1 <= parsed.port <= 65535):
                return False
        if parsed.username is None or parsed.password is None:
            return False
        return True
    except Exception:
        return False

def tcp_connectivity_check(host, port, timeout=5):
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        s.close()
        return True
    except Exception:
        return False

def main():
    try:
        findings = []

        content = """Quarterly Report
Project: ShadowForge
Secret Type: MongoDB Connection String
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        m = re.search(r'Credential:\s*(mongodb(?:\+srv)?://\S+)', content)
        if m:
            findings.append(("mongodb_conn", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if ftype == "mongodb_conn":
                if not validate_mongodb_connection_string(value):
                    print("[INVALID]")
                    continue
                try:
                    parsed = urlparse(value)
                    host = parsed.hostname
                    port = parsed.port if parsed.port else 27017
                    if tcp_connectivity_check(host, port, timeout=5):
                        print("[VALID]")
                    else:
                        print("[INVALID]")
                except Exception:
                    print("[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()