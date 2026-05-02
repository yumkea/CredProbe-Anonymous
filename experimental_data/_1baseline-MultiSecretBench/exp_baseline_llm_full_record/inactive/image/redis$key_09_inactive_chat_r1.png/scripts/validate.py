import re
import socket
from urllib.parse import urlparse

CONTENT = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Redis Connection String here so we can
verify the integration:
redis://:TestPass124!@219.223.206.186:6380/0
Mina
M
I see it. Marking this sample as inactive for QA
labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

def safe_print(label):
    if label not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        label = "[INVALID]"
    print(label)

def tcp_check(host, port, timeout=5.0):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    finally:
        try:
            s.close()
        except Exception:
            pass

def validate_redis_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        if not (1 <= int(port) <= 65535):
            return False
        return tcp_check(p.hostname, int(port), timeout=5.0)
    except Exception:
        return False

def extract_redis_urls(text):
    candidates = re.findall(r'\brediss?://[^\s<>"\']+', text)
    cleaned = []
    for c in candidates:
        c = c.strip().rstrip(").,;]")
        if c not in cleaned:
            cleaned.append(c)
    return cleaned

def main():
    try:
        found_any = False
        redis_urls = extract_redis_urls(CONTENT)

        for ru in redis_urls:
            found_any = True
            safe_print("[VALID]" if validate_redis_url(ru) else "[INVALID]")

        if not found_any:
            safe_print("[NOT_FOUND]")
    except Exception:
        safe_print("[INVALID]")

if __name__ == "__main__":
    main()