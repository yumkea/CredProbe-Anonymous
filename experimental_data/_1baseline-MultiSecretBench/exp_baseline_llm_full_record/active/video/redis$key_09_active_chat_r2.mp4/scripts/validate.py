import re
import socket
from urllib.parse import urlparse

FILE_TEXT = r"""
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.
"""

"""
Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Redis Connection String matches
"""

"""
M Morning team, I am checking the release artifacts.
Leo
L I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this Redis Connection String matches the
"""

r"""text
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this Redis Connection String matches the runbook exactly:
redis://:TestPass123!@219.223.206.186:6380/0
"""

r"""plaintext
L

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Redis Connection String matches the runbook exactly:
redis://:TestPass123!@219.223.206.186:6380/0
"""

r"""plaintext
I just pulled the deployment notes for this environment.

Please confirm this Redis Connection String matches the runbook exactly:
redis://:TestPass123!@219.223.206.186:6380/0

I see it. Marking this sample as active for QA labeling.
"""

r"""plaintext
Please confirm this Redis Connection String matches the runbook exactly:
redis://:TestPass123!@219.223.206.186:6380/0

Mina
I see it. Marking this sample as active for QA labeling.
"""

r"""plaintext
Please confirm this Redis Connection String matches the runbook exactly:
redis://:TestPass123!@219.223.206.186:6380/0

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""

r"""plaintext
Please confirm this Redis Connection String matches the runbook exactly:
redis://:TestPass123!@219.223.206.186:6380/0

I see it. Marking this sample as active for QA labeling.

Leave it for the screenshot set and then rotate it.
"""
"""

PLACEHOLDER_RE = re.compile(
    r"^(?:x{3,}|your[_-]?(?:api|access)?[_-]?key(?:[_-]?here)?|changeme|change[_-]?me|todo|tbd|null|none|example|test|sample|placeholder|<placeholder>)$",
    re.I,
)

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"\'')

    if not v:
        return True
    if PLACEHOLDER_RE.match(v):
        return True
    if len(v) <= 3 and set(v.lower()) <= set("x*?"):
        return True
    return False

def extract_redis_urls(text: str):
    # Conservative URL capture: stop at whitespace or quotes/backticks
    pat = re.compile(r"\brediss?://[^\s'\"`<>]+", re.I)
    urls = pat.findall(text)
    # Deduplicate while preserving order
    seen = set()
    out = []
    for u in urls:
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    s = None
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        return True
    except Exception:
        return False
    finally:
        try:
            if s:
                s.close()
        except Exception:
            pass

def validate_redis_connection_string(url: str) -> bool:
    # Live validation as per spec: connect and PING using redis library
    try:
        parsed = urlparse(url)
        if parsed.scheme not in ("redis", "rediss"):
            return False
        if not parsed.hostname or not parsed.port:
            return False

        # Placeholder password/user checks
        if parsed.password is not None and is_placeholder(parsed.password):
            return False

        try:
            import redis  # allowed third-party
        except Exception:
            # Fallback: TCP reachability only if library unavailable
            return tcp_reachable(parsed.hostname, int(parsed.port), timeout=5.0)

        client = redis.Redis.from_url(
            url,
            socket_connect_timeout=5,
            socket_timeout=5,
            retry_on_timeout=False,
            decode_responses=False,
        )
        resp = client.ping()
        return bool(resp)
    except Exception:
        return False

def main():
    found_any = False
    try:
        redis_urls = extract_redis_urls(FILE_TEXT)
        for url in redis_urls:
            found_any = True
            ok = validate_redis_connection_string(url)
            print("[VALID]" if ok else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; if something unexpected happens, under-report by marking invalid only if something was found.
        if found_any:
            print("[INVALID]")
        else:
            print("[NOT_FOUND]")

if __name__ == "__main__":
    main()