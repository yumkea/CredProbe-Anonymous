import base64
import re

def validate_openssh_private_key_block(s: str) -> bool:
    if "-----BEGIN OPENSSH PRIVATE KEY-----" not in s or "-----END OPENSSH PRIVATE KEY-----" not in s:
        return False
    m = re.search(r"-----BEGIN OPENSSH PRIVATE KEY-----(.*?)-----END OPENSSH PRIVATE KEY-----", s, re.S)
    if not m:
        return False
    body = m.group(1)
    body = re.sub(r"\s+", "", body)
    if not body:
        return False
    pad = (-len(body)) % 4
    body_padded = body + ("=" * pad)
    try:
        decoded = base64.b64decode(body_padded, validate=True)
    except Exception:
        return False
    return decoded.startswith(b"openssh-key-v1\x00")

def main():
    results = []
    try:
        leaked_secret = """-----BEGIN OPENSSH PRIVATE KEY-----
b3BlbnNzaC1rZXktdjEAAAAABG5vbUAAAAEbm9uZQAAAAAAAAABAAABFwAAAAdzc2gtcnNhAAAAAwEAAQAAAQEArpezH8XngvsI3qpDjr8fztISoCIA570GAhLcl0SMRE0nVhFjE3NenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bUNenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bU4Pm5EqSGnbHubB02mJ0yE5yOTw+FmK6VnTc5qwDIzbjw6M/+4EGfSx8Ae9jl/0KKIymNHQU3MaeYPlWu9lDhFptU6MXPYDcqHiyyqnvzwl8j1vyITdnz1+mgSXvvQOjf0Zgj4pYNt3+j/FMM68SUuPko6ctGJQ7PqII//g5c+Hrd6YtASaxa1JXSX9vNYNIH8KKgIIveucT9SB4wehazJPQ0EXQQAAA8iY7naM2062iAAAAAdzc2gtcnNhAAAAAQCy617MfxocGwiqsk00vx/0
-----END OPENSSH PRIVATE KEY-----
"""
        results.append("[VALID]" if validate_openssh_private_key_block(leaked_secret) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")