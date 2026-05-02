import re, socket
from urllib.parse import urlparse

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
        host = u.hostname
        port = u.port or (6379 if u.scheme == "redis" else 6380)
        if not host or not (1 <= int(port) <= 65535):
            return False
        return tcp_check(host, int(port), timeout=5)
    except Exception:
        return False

def main():
    found_any = False
    labels = []

    text = """Quarterly Report
Project: ShadowForge
Secret Type: Redis Connection String
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: redis://:TestPass123!@219.223.206.186:6380/0
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""

    redis_urls = re.findall(r'\bredis(?:s)?://[^\s\'"]+', text)
    seen = set()
    for url in redis_urls:
        if url in seen:
            continue
        seen.add(url)
        found_any = True
        try:
            labels.append("[VALID]" if validate_redis_url(url) else "[INVALID]")
        except Exception:
            labels.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
    else:
        for lab in labels:
            print(lab)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")