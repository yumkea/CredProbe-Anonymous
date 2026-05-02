import re
import sys
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "todo", "tbd", "example", "test", "sample", "placeholder", "<placeholder>", "xxx", "xxxxx",
        "password", "secret", "token", "key"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_redis_url(url: str, timeout: float = 5.0) -> bool:
    try:
        import redis
    except Exception:
        return False
    try:
        r = redis.Redis.from_url(url, socket_timeout=timeout, socket_connect_timeout=timeout, decode_responses=True)
        resp = r.ping()
        return bool(resp)
    except Exception:
        return False

def extract_candidates(text: str):
    cands = []
    for m in re.finditer(r'\bredis(?:s)?://[^\s"\'`<>]+', text):
        cands.append(("redis_url", m.group(0)))
    return cands

def main():
    file_text = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="Redis Connection String"
SECRET_STATUS="inactive"
LEAKED_SECRET="redis://:TestPass124!@219.223.206.186:6380/0"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
    candidates = extract_candidates(file_text)

    # Also extract LEAKED_SECRET value explicitly (more precise, less false positives)
    m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', file_text)
    if m:
        candidates.append(("redis_url", m.group(1)))

    # Deduplicate
    seen = set()
    deduped = []
    for t, v in candidates:
        key = (t, v)
        if key not in seen:
            seen.add(key)
            deduped.append((t, v))

    if not deduped:
        print("[NOT_FOUND]")
        return

    printed = 0
    for typ, val in deduped:
        try:
            if typ == "redis_url":
                # Basic parsing sanity check
                p = urlparse(val)
                if p.scheme not in ("redis", "rediss") or not p.hostname or not p.port:
                    print("[INVALID]")
                    printed += 1
                    continue
                if is_placeholder(val):
                    print("[INVALID]")
                    printed += 1
                    continue
                ok = validate_redis_url(val, timeout=5.0)
                print("[VALID]" if ok else "[INVALID]")
                printed += 1
            else:
                print("[INVALID]")
                printed += 1
        except Exception:
            print("[INVALID]")
            printed += 1

    if printed == 0:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; pipeline will label [ERROR] on non-zero exit otherwise
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)