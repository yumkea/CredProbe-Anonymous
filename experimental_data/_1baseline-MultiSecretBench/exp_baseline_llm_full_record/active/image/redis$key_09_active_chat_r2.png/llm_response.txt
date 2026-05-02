import re
import sys
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        # Live check: TCP connectivity to host:port (safer than authenticating)
        return tcp_check(p.hostname, p.port, timeout=5)
    except Exception:
        return False

def main():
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

    # Redis connection strings
    redis_urls = set(re.findall(r'\brediss?://[^\s<>"\']+\b', text))
    for u in redis_urls:
        findings.append(("redis_url", u))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, val in findings:
        try:
            if kind == "redis_url":
                ok = validate_redis_url(val)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must exit 0 and must not print [ERROR]
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)