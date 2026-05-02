import re
import socket
from urllib.parse import urlparse

def validate_redis_conn(conn: str) -> str:
    try:
        u = urlparse(conn)
        if u.scheme not in ("redis", "rediss"):
            return "[INVALID]"
        host = u.hostname
        port = u.port or (6380 if u.scheme == "rediss" else 6379)
        if not host or not (1 <= int(port) <= 65535):
            return "[INVALID]"
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5.0)
        try:
            s.connect((host, int(port)))
        finally:
            try:
                s.close()
            except Exception:
                pass
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    content = """Service Configuration Manual
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Redis Connection String
Status Label: inactive
Exact Credential: redis://:TestPass124!@219.223.206.186:6380/0
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation.
"""

    try:
        found_any = False
        # Detect redis connection strings
        redis_candidates = re.findall(r'\bredis(?:s)?://[^\s<>"\']+', content)
        # Prefer exact credential line if present
        m = re.search(r'Exact Credential:\s*(redis(?:s)?://\S+)', content)
        if m:
            redis_candidates = [m.group(1)] + [c for c in redis_candidates if c != m.group(1)]

        outputs = []
        seen = set()
        for c in redis_candidates:
            if c in seen:
                continue
            seen.add(c)
            found_any = True
            outputs.append(validate_redis_conn(c))

        if not found_any:
            print("[NOT_FOUND]")
            return

        for o in outputs:
            print(o)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()