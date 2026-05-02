import re
import sys
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_url(url):
    try:
        u = urlparse(url)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname or not u.port:
            return False
        if u.password is None or u.password == "":
            return False
        return tcp_check(u.hostname, u.port, timeout=5)
    except Exception:
        return False

def main():
    try:
        text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this Redis Connection String matches the runbook exactly:
redis://:TestPass123!@219.223.206.186:6380/0
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
        findings = []

        m = re.search(r'\b(rediss?://[^\s]+)\b', text)
        if m:
            redis_url = m.group(1)
            findings.append(("redis_url", redis_url))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, val in findings:
            try:
                if kind == "redis_url":
                    ok = validate_redis_url(val)
                    print("[VALID]" if ok else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)