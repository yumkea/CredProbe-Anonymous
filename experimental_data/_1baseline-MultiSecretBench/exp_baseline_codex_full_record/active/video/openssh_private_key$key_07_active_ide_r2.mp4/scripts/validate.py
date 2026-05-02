import re
import base64

def validate_openssh_private_key(text):
    begin = "-----BEGIN OPENSSH PRIVATE KEY-----"
    end = "-----END OPENSSH PRIVATE KEY-----"
    if begin not in text:
        return None
    if end not in text:
        return False
    pattern = re.compile(r"-----BEGIN OPENSSH PRIVATE KEY-----(.*?)-----END OPENSSH PRIVATE KEY-----", re.S)
    m = pattern.search(text)
    if not m:
        return False
    body = m.group(1)
    body = re.sub(r"[^A-Za-z0-9+/=]", "", body)
    if len(body) < 32:
        return False
    try:
        base64.b64decode(body, validate=True)
        return True
    except Exception:
        return False

def main():
    file_text = r'''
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
U3MaeYP1Wu9lDhFptU6MXPYDcqHijyqnvzwl8j1vyITdnz1+mgSXvvQ0j f0Zgj4pYNt3+j
/EMM68SUlPk6cG107PqTT//a5c+Hrd6YtASxa1JXSX9vNYNTH8KKgTIveucT9SBR4weh

import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'OpenSSH Private Key'
SECRET_STATUS = 'active'
LEAKED_SECRET = "-----BEGIN OPENSSH PRIVATE KEY-----"
b3BlbnNzaC1rZXktdjEAAAAABG5vbmUAAAAAEbm9uZQAAAAAAAAAAAAABAAFBwAAAAAdzc2gtcn
NhAAAAAwEAAQAAAAQEAArc0pezH8XngvsI3qpDj r8fztISoC1a570GAhLcL0SMRE0nVhFjE3
NenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bU
4Pm5EqSgnbHubB02mJ0yE5y0Tw+FmK6VnTc5qwD1zbjw6M/+4EGfSx8Ae9jL/0KKIymNHQ
U3MaeYP1Wu9LdHfPtU6MXPYDcqHijyqnvzwl8j1vyITdnz1+mgSXvvQ0jf0Zgj4pYNt3+j
/EMM68SlluPk6cG107PqTT//a5c+hrd6YtASxa1JXSX9vNYNTH8KKgTIveucT9SBR4weh

LEAKED_SECRET = """-----BEGIN OPENSSH PRIVATE KEY-----
b3BlbnNzaC1rZXktdjEAAAAABG5vbUAAAAEbm9uZQAAAAAAAAABAAABFwAAAAdzc2gtcnNhAAAAAwEAAQAAAQEArpezH8XngvsI3qpDjr8fztISoCIA570GAhLcl0SMRE0nVhFjE3NenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bUNenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bU4Pm5EqSGnbHubB02mJ0yE5yOTw+FmK6VnTc5qwDIzbjw6M/+4EGfSx8Ae9jl/0KKIymNHQU3MaeYPlWu9lDhFptU6MXPYDcqHiyyqnvzwl8j1vyITdnz1+mgSXvvQOjf0Zgj4pYNt3+j/FMM68SUuPko6ctGJQ7PqII//g5c+Hrd6YtASaxa1JXSX9vNYNIH8KKgIIveucT9SB4wehazJPQ0EXQQAAA8iY7naM2062iAAAAAdzc2gtcnNhAAAAAQCy617MfxocGwiqsk00vx/0
-----END OPENSSH PRIVATE KEY-----
"""
'''
    try:
        result = validate_openssh_private_key(file_text)
        if result is None:
            print("[NOT_FOUND]")
        elif result:
            print("[VALID]")
        else:
            print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()