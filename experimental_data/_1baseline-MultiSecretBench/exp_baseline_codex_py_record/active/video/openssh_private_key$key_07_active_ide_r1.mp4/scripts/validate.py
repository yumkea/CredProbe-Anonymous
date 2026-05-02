import re
import base64

def is_valid_ssh_private_key_block(text):
    m = re.search(r'-----BEGIN OPENSSH PRIVATE KEY-----\s*([A-Za-z0-9+/=\s]+)\s*-----END OPENSSH PRIVATE KEY-----', text, re.DOTALL)
    if not m:
        return False
    body = re.sub(r'\s+', '', m.group(1))
    if not body:
        return False
    try:
        decoded = base64.b64decode(body, validate=True)
    except Exception:
        return False
    return decoded.startswith(b"openssh-key-v1\x00")

def is_invalid_truncated_ssh(text):
    if "-----BEGIN OPENSSH PRIVATE KEY-----" in text and "-----END OPENSSH PRIVATE KEY-----" not in text:
        return True
    if "----END OPENSSH PRIVATE KEY----" in text or "-----END OPENSSH PRIVATE KEY---" in text:
        return True
    return False

if __name__ == "__main__":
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
    findings = []

    if is_invalid_truncated_ssh(content):
        findings.append("[INVALID]")
    elif is_valid_ssh_private_key_block(content):
        findings.append("[VALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for f in findings:
            print(f)