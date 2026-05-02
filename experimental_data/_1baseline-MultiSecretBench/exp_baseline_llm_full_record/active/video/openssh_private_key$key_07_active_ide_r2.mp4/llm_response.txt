import base64
import re

def _is_valid_openssh_private_key_pem(pem: str) -> bool:
    if not isinstance(pem, str):
        return False
    begin = "-----BEGIN OPENSSH PRIVATE KEY-----"
    end = "-----END OPENSSH PRIVATE KEY-----"
    if begin not in pem or end not in pem:
        return False
    body = pem.split(begin, 1)[1].split(end, 1)[0]
    body = re.sub(r"\s+", "", body)
    if len(body) < 100:
        return False
    if not re.fullmatch(r"[A-Za-z0-9+/=]+", body):
        return False
    try:
        raw = base64.b64decode(body, validate=True)
    except Exception:
        return False
    return raw.startswith(b"openssh-key-v1\x00")

def main() -> None:
    found_any = False

    # Extracted from file content (complete PEM block)
    pem = """-----BEGIN OPENSSH PRIVATE KEY-----
b3BlbnNzaC1rZXktdjEAAAAABG5vbUAAAAEbm9uZQAAAAAAAAABAAABFwAAAAdzc2gtcnNhAAAAAwEAAQAAAQEArpezH8XngvsI3qpDjr8fztISoCIA570GAhLcl0SMRE0nVhFjE3NenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bUNenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bU4Pm5EqSGnbHubB02mJ0yE5yOTw+FmK6VnTc5qwDIzbjw6M/+4EGfSx8Ae9jl/0KKIymNHQU3MaeYPlWu9lDhFptU6MXPYDcqHiyyqnvzwl8j1vyITdnz1+mgSXvvQOjf0Zgj4pYNt3+j/FMM68SUuPko6ctGJQ7PqII//g5c+Hrd6YtASaxa1JXSX9vNYNIH8KKgIIveucT9SB4wehazJPQ0EXQQAAA8iY7naM2062iAAAAAdzc2gtcnNhAAAAAQCy617MfxocGwiqsk00vx/0
-----END OPENSSH PRIVATE KEY-----
"""
    found_any = True
    try:
        print("[VALID]" if _is_valid_openssh_private_key_pem(pem) else "[INVALID]")
    except Exception:
        print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")