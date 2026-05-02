import re
import socket
from urllib.parse import urlparse

def validate_redis_connection_string(conn_str):
    try:
        parsed = urlparse(conn_str)
        if parsed.scheme not in ("redis", "rediss"):
            return False
        if not parsed.hostname:
            return False
        port = parsed.port if parsed.port else (6380 if parsed.scheme == "rediss" else 6379)
        if not (1 <= int(port) <= 65535):
            return False
        if parsed.path and parsed.path != "/":
            if not re.fullmatch(r"/\d+", parsed.path):
                return False
        s = socket.create_connection((parsed.hostname, port), timeout=5)
        try:
            s.close()
        except Exception:
            pass
        return True
    except Exception:
        return False

def main():
    try:
        text = """Quarterly Report
Project: ShadowForge
Secret Type: Redis Connection String
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: redis://:TestPass123!@219.223.206.186:6380/0
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        found = []

        m = re.search(r'Credential:\s*(redis://[^\s]+)', text, flags=re.IGNORECASE)
        if m:
            found.append(("redis", m.group(1).strip()))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "redis":
                print("[VALID]" if validate_redis_connection_string(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()