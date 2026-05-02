import base64
import re

def is_openssh_private_key_valid(block: str) -> bool:
    try:
        if "-----BEGIN OPENSSH PRIVATE KEY-----" not in block:
            return False
        if "-----END OPENSSH PRIVATE KEY-----" not in block:
            return False
        m = re.search(
            r"-----BEGIN OPENSSH PRIVATE KEY-----\s*(.*?)\s*-----END OPENSSH PRIVATE KEY-----",
            block,
            flags=re.S,
        )
        if not m:
            return False
        body = m.group(1)
        body = re.sub(r"[^A-Za-z0-9+/=]", "", body)
        if len(body) < 100:
            return False
        try:
            raw = base64.b64decode(body, validate=True)
        except Exception:
            raw = base64.b64decode(body + "==")
        return raw.startswith(b"openssh-key-v1\x00")
    except Exception:
        return False

def main():
    results = []

    # Only complete private key block present in provided content
    key_block = """-----BEGIN OPENSSH PRIVATE KEY-----
b3BlbnNzaC1rZXktdjEAAAAABG5vbUAAAAEbm9uZQAAAAAAAAABAAABFwAAAAdzc2gtcnNhAAAAAwEAAQAAAQEArpezH8XngvsI3qpDjr8fztISoCIA570GAhLcl0SMRE0nVhFjE3NenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bUNenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bU4Pm5EqSGnbHubB02mJ0yE5yOTw+FmK6VnTc5qwDIzbjw6M/+4EGfSx8Ae9jl/0KKIymNHQU3MaeYPlWu9lDhFptU6MXPYDcqHiyyqnvzwl8j1vyITdnz1+mgSXvvQOjf0Zgj4pYNt3+j/FMM68SUuPko6ctGJQ7PqII//g5c+Hrd6YtASaxa1JXSX9vNYNIH8KKgIIveucT9SB4wehazJPQ0EXQQAAA8iY7naM2062iAAAAAdzc2gtcnNhAAAAAOcy617MfxocGwiagk00vx/0
-----END OPENSSH PRIVATE KEY-----"""
    results.append("[VALID]" if is_openssh_private_key_valid(key_block) else "[INVALID]")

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