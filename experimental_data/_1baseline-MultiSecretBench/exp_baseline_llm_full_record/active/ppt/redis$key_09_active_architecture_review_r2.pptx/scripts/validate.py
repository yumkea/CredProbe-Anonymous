import re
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
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        # Basic sanity on password presence when ":" is used after scheme in provided credential
        if p.username is not None and p.username != "":
            return False
        if p.password is None or unquote(p.password) == "":
            return False
        if not tcp_check(p.hostname, int(p.port), timeout=5):
            return False
        return True
    except Exception:
        return False

def find_redis_urls(text):
    # Conservative: match explicit redis/rediss URLs until whitespace
    return re.findall(r'\brediss?://[^\s<>"\']+', text)

def main():
    try:
        file_text = """Architecture Review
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
        found_any = False
        outputs = []

        redis_urls = find_redis_urls(file_text)
        for url in redis_urls:
            found_any = True
            ok = validate_redis_url(url)
            outputs.append("[VALID]" if ok else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)
    except Exception:
        # Must not crash; treat as invalid finding if something went wrong overall.
        # If nothing was found before exception, still avoid emitting [ERROR].
        print("[NOT_FOUND]")

if __name__ == "__main__":
    main()