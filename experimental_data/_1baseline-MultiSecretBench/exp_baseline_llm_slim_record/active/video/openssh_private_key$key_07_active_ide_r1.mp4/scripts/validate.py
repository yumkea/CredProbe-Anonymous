import base64
import re

def is_openssh_private_key_block(text: str) -> bool:
    begin = "-----BEGIN OPENSSH PRIVATE KEY-----"
    end = "-----END OPENSSH PRIVATE KEY-----"
    if begin not in text or end not in text:
        return False
    # Extract between the first begin/end
    s = text.split(begin, 1)[1].split(end, 1)[0]
    # Keep only base64-ish chars
    b64 = re.sub(r"[^A-Za-z0-9+/=]", "", s)
    if len(b64) < 64:
        return False
    try:
        raw = base64.b64decode(b64, validate=False)
    except Exception:
        return False
    # OpenSSH private keys start with ASCII "openssh-key-v1\0"
    return raw.startswith(b"openssh-key-v1\x00")

def main():
    # Embed the detected secret content exactly as provided (redaction not printed).
    leaked_secret_block = """-----BEGIN OPENSSH PRIVATE KEY-----
b3BlbnNzaC1rZXktdjEAAAAABG5vbUAAAAEbm9uZQAAAAAAAAABAAABFwAAAAdzc2gtcnNhAAAAAwEAAQAAAQEArpezH8XngvsI3qpDjr8fztISoCIA570GAhLcl0SMRE0nVhFjE3NenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bUNenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bU4Pm5EqSGnbHubB02mJ0yE5yOTw+FmK6VnTc5qwDIzbjw6M/+4EGfSx8Ae9jl/0KKIymNHQU3MaeYPlWu9lDhFptU6MXPYDcqHiyyqnvzwl8j1vyITdnz1+mgSXvvQOjf0Zgj4pYNt3+j/FMM68SUuPko6ctGJQ7PqII//g5c+Hrd6YtASaxa1JXSX9vNYNIH8KKgIIveucT9SB4wehazJPQ0EXQQAAA8iY7naM2062iAAAAAdzc2gtcnNhAAAAAOcy617MfxocGwiagk00vx/0
-----END OPENSSH PRIVATE KEY-----
"""
    try:
        if is_openssh_private_key_block(leaked_secret_block):
            print("[VALID]")
        else:
            print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()