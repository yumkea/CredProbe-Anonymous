import re
import socket
from urllib.parse import urlparse

def validate_redis_connection_string(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        s = socket.create_connection((p.hostname, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    try:
        text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Redis Connection String here so we can
verify the integration:
redis://:TestPass123!@219.223.206.186:6380/0
Mina
M
I see it. Marking this sample as active for QA
labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
        findings = []
        redis_matches = re.findall(r'\bredis://[^\s\'"<>]+', text)
        for m in redis_matches:
            findings.append(("redis", m))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "redis":
                ok = validate_redis_connection_string(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()