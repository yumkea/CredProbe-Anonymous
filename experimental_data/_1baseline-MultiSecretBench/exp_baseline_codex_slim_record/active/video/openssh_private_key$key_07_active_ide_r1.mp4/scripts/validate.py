import base64
import re

def is_valid_openssh_private_key_block(text):
    begin = "-----BEGIN OPENSSH PRIVATE KEY-----"
    end = "-----END OPENSSH PRIVATE KEY-----"
    if begin not in text or end not in text:
        return False
    m = re.search(r"-----BEGIN OPENSSH PRIVATE KEY-----(.*?)-----END OPENSSH PRIVATE KEY-----", text, re.S)
    if not m:
        return False
    body = m.group(1)
    cleaned = re.sub(r"[^A-Za-z0-9+/=]", "", body)
    if len(cleaned) < 32:
        return False
    try:
        decoded = base64.b64decode(cleaned, validate=False)
    except Exception:
        return False
    return decoded.startswith(b"openssh-key-v1\x00")

def main():
    try:
        found = []

        # Extracted candidates from provided content
        leaked_secret_literal = "-----BEGIN OPENSSH PRIVATE KEY-----"
        if leaked_secret_literal:
            # header-only key marker without valid END/body in same variable
            found.append(False)

        full_block_candidate = """-----BEGIN OPENSSH PRIVATE KEY-----
b3BlbnNzaC1rZXktdjEAAAAABG5vbUAAAAEbm9uZQAAAAAAAAABAAABFwAAAAdzc2gtcnNhAAAAAwEAAQAAAQEArpezH8XngvsI3qpDjr8fztISoCIA570GAhLcl0SMRE0nVhFjE3NenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bUNenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bU4Pm5EqSGnbHubB02mJ0yE5yOTw+FmK6VnTc5qwDIzbjw6M/+4EGfSx8Ae9jl/0KKIymNHQU3MaeYPlWu9lDhFptU6MXPYDcqHiyyqnvzwl8j1vyITdnz1+mgSXvvQOjf0Zgj4pYNt3+j/FMM68SUuPko6ctGJQ7PqII//g5c+Hrd6YtASaxa1JXSX9vNYNIH8KKgIIveucT9SB4wehazJPQ0EXQQAAA8iY7naM2062iAAAAAdzc2gtcnNhAAAAAOcy617MfxocGwiagk00vx/0
-----END OPENSSH PRIVATE KEY-----"""
        found.append(is_valid_openssh_private_key_block(full_block_candidate))

        malformed_end_candidate = """-----BEGIN OPENSSH PRIVATE KEY-----
...
-----END OPENSSH PRIVATE KEY---
"""
        found.append(is_valid_openssh_private_key_block(malformed_end_candidate))

        malformed_begin_end_candidate = """----END OPENSSH PRIVATE KEY----"""
        found.append(is_valid_openssh_private_key_block(malformed_begin_end_candidate))

        if not found:
            print("[NOT_FOUND]")
            return

        for ok in found:
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()