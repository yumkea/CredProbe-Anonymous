import re
import base64

def is_valid_openssh_private_key_block(text: str) -> bool:
    m = re.search(r"-----BEGIN OPENSSH PRIVATE KEY-----\s*(.*?)\s*-----END OPENSSH PRIVATE KEY-----", text, re.DOTALL)
    if not m:
        return False
    body = m.group(1)
    b64 = re.sub(r"[^A-Za-z0-9+/=]", "", body)
    if len(b64) < 32:
        return False
    pad = (-len(b64)) % 4
    b64_padded = b64 + ("=" * pad)
    try:
        decoded = base64.b64decode(b64_padded, validate=False)
    except Exception:
        return False
    return decoded.startswith(b"openssh-key-v1\x00")

def main():
    try:
        content = r'''
import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'OpenSSH Private Key'
SECRET_STATUS = 'active'
LEAKED_SECRET = "-----BEGIN OPENSSH PRIVATE KEY-----"
b3BlbnNzaC1rZXktdjEAAAAABG5vbmUAAAAAEbm9uZQAAAAAAAAAAABAAFBwAAAAAdzc2gtcn
NhAAAAAwEAAQAAAAQEAArc0pezH8XngvsI3qpDj r8fztISoC1a570GAhLcL0SMRE0nVhFjE3
NenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bU
4Pm5EqSgnbHubB02mJ0yE5y0Tw+FmK6VnTc5qwD1zbjw6M/+4EGfSx8Ae9j1/0KKIymNHQ
U3MaeYP1Wu9lDhFptU6MXPYDcqHijyqnvzwl8j1vyITdnz1+mgSXvvQ0jf0Zgj4pYNt3+j
/EMM68SUlPk6cG107PqTT//a5c+Hrd6YtASxa1JXSX9vNYNTH8KKgTIveucT9SR4weh
'''
        found_any = "BEGIN OPENSSH PRIVATE KEY" in content
        if not found_any:
            print("[NOT_FOUND]")
            return
        print("[VALID]" if is_valid_openssh_private_key_block(content) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()