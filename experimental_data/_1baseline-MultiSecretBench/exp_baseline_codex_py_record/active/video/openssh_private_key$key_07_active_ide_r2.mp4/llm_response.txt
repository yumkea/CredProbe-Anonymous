import re
import base64

def is_base64_decodable(s: str) -> bool:
    s = re.sub(r"\s+", "", s)
    if not s:
        return False
    padding = (-len(s)) % 4
    s += "=" * padding
    try:
        base64.b64decode(s, validate=False)
        return True
    except Exception:
        return False

def validate_openssh_private_key_block(block: str) -> bool:
    if "-----BEGIN OPENSSH PRIVATE KEY-----" not in block:
        return False
    if "-----END OPENSSH PRIVATE KEY-----" not in block:
        return False
    body = block.split("-----BEGIN OPENSSH PRIVATE KEY-----", 1)[1].split("-----END OPENSSH PRIVATE KEY-----", 1)[0]
    body = re.sub(r"[^A-Za-z0-9+/=\n\r\t ]", "", body)
    if not is_base64_decodable(body):
        return False
    cleaned = re.sub(r"\s+", "", body)
    try:
        decoded = base64.b64decode(cleaned + "=" * ((4 - len(cleaned) % 4) % 4), validate=False)
    except Exception:
        return False
    return b"openssh-key-v1" in decoded

def main():
    try:
        content = r'''
import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'OpenSSH Private Key'
SECRET_STATUS = 'active'
LEAKED_SECRET = """-----BEGIN OPENSSH PRIVATE KEY-----
b3BlbnNzaC1rZXktdjEAAAAABG5vbUAAAAEbm9uZQAAAAAAAAABAAABFwAAAAdzc2gtcnNhAAAAAwEAAQAAAQEArpezH8XngvsI3qpDjr8fztISoCIA570GAhLcl0SMRE0nVhFjE3NenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bUNenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bU4Pm5EqSGnbHubB02mJ0yE5yOTw+FmK6VnTc5qwDIzbjw6M/+4EGfSx8Ae9jl/0KKIymNHQU3MaeYPlWu9lDhFptU6MXPYDcqHiyyqnvzwl8j1vyITdnz1+mgSXvvQOjf0Zgj4pYNt3+j/FMM68SUuPko6ctGJQ7PqII//g5c+Hrd6YtASaxa1JXSX9vNYNIH8KKgIIveucT9SB4wehazJPQ0EXQQAAA8iY7naM2062iAAAAAdzc2gtcnNhAAAAAQCy617MfxocGwiqsk00vx/0
-----END OPENSSH PRIVATE KEY-----
"""
'''
        blocks = re.findall(r"-----BEGIN OPENSSH PRIVATE KEY-----.*?-----END OPENSSH PRIVATE KEY-----", content, flags=re.S)
        if not blocks:
            print("[NOT_FOUND]")
            return
        for b in blocks:
            print("[VALID]" if validate_openssh_private_key_block(b) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()