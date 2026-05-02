import base64
import re
import sys

CONTENT = r"""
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

SECRET_TYPE = 'OpenSSH Private Key'
SECRET_STATUS = 'active'
LEAKED_SECRET = """-----BEGIN OPENSSH PRIVATE KEY-----
b3BlbnNzaC1rZXktdjEAAAAABG5vbUAAAAEbm9uZQAAAAAAAAABAAABFwAAAAdzc2gtcnNhAAAAAwEAAQAAAQEArpezH8XngvsI3qpDjr8fztISoCIA570GAhLcl0SMRE0nVhFjE3NenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bUNenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bU4Pm5EqSGnbHubB02mJ0yE5yOTw+FmK6VnTc5qwDIzbjw6M/+4EGfSx8Ae9jl/0KKIymNHQU3MaeYPlWu9lDhFptU6MXPYDcqHiyyqnvzwl8j1vyITdnz1+mgSXvvQOjf0Zgj4pYNt3+j/FMM68SUuPko6ctGJQ7PqII//g5c+Hrd6YtASaxa1JXSX9vNYNIH8KKgIIveucT9SB4wehazJPQ0EXQQAAA8iY7naM2062iAAAAAdzc2gtcnNhAAAAAOcy617MfxocGwiagk00vx/0
-----END OPENSSH PRIVATE KEY-----
"""
"""

def _is_base64ish(s: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9+/=\s]+", s) is not None

def validate_openssh_private_key_block(block: str) -> bool:
    if "-----BEGIN OPENSSH PRIVATE KEY-----" not in block:
        return False
    if "-----END OPENSSH PRIVATE KEY-----" not in block:
        return False
    m = re.search(
        r"-----BEGIN OPENSSH PRIVATE KEY-----\s*(.*?)\s*-----END OPENSSH PRIVATE KEY-----",
        block,
        flags=re.DOTALL,
    )
    if not m:
        return False
    body = re.sub(r"\s+", "", m.group(1))
    if not body or len(body) < 64:
        return False
    if not _is_base64ish(body):
        return False
    try:
        decoded = base64.b64decode(body, validate=False)
    except Exception:
        return False
    if not decoded or b"openssh-key-v1" not in decoded[:64]:
        return False
    return True

def main() -> None:
    try:
        blocks = re.findall(
            r"-----BEGIN OPENSSH PRIVATE KEY-----.*?-----END OPENSSH PRIVATE KEY-----",
            CONTENT,
            flags=re.DOTALL,
        )
        # De-duplicate exact matches
        uniq = []
        seen = set()
        for b in blocks:
            k = re.sub(r"\s+", "", b)
            if k not in seen:
                seen.add(k)
                uniq.append(b)

        if not uniq:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for b in uniq:
            ok = False
            try:
                ok = validate_openssh_private_key_block(b)
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; print invalid for the single overall failure
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()