import re
import base64
import json

FILE_TEXT = r"""import logging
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
"""

def safe_b64decode(data: str) -> bool:
    try:
        s = re.sub(r"\s+", "", data)
        if not s:
            return False
        pad = (-len(s)) % 4
        s2 = s + ("=" * pad)
        base64.b64decode(s2, validate=True)
        return True
    except Exception:
        return False

def validate_openssh_private_key_block(block: str) -> bool:
    try:
        begin = "-----BEGIN OPENSSH PRIVATE KEY-----"
        end = "-----END OPENSSH PRIVATE KEY-----"
        if begin not in block:
            return False
        if end not in block:
            return False
        inner = block.split(begin, 1)[1]
        inner = inner.split(end, 1)[0]
        if not safe_b64decode(inner):
            return False
        # Check the OpenSSH magic string exists after decoding (best-effort)
        s = re.sub(r"\s+", "", inner)
        pad = (-len(s)) % 4
        raw = base64.b64decode(s + ("=" * pad))
        return b"openssh-key-v1" in raw
    except Exception:
        return False

def validate_ssh_public_key(line: str) -> bool:
    try:
        parts = line.strip().split()
        if len(parts) < 2:
            return False
        ktype, kb64 = parts[0], parts[1]
        if not re.fullmatch(r"(ssh-rsa|ssh-ed25519|ecdsa-sha2-[A-Za-z0-9-]+)", ktype):
            return False
        return safe_b64decode(kb64)
    except Exception:
        return False

def main():
    results = []
    try:
        # 1) OpenSSH private key blocks (well-formed BEGIN...END)
        for m in re.finditer(r"-----BEGIN OPENSSH PRIVATE KEY-----[\s\S]*?-----END OPENSSH PRIVATE KEY-----", FILE_TEXT):
            blk = m.group(0)
            results.append("[VALID]" if validate_openssh_private_key_block(blk) else "[INVALID]")

        # 2) Truncated/malformed OpenSSH markers present without proper END marker
        # (e.g., typos like ---END or ----END or missing dashes)
        if not results:
            if "-----BEGIN OPENSSH PRIVATE KEY-----" in FILE_TEXT:
                # Try to collect nearby base64-ish text (best-effort) and validate base64 only
                # If base64 chunk decodes and contains magic after decode, VALID, else INVALID.
                tail = FILE_TEXT.split("-----BEGIN OPENSSH PRIVATE KEY-----", 1)[1]
                # stop at first occurrence of any END-like marker or triple quotes or code boundary
                stop_match = re.search(r"(-----END OPENSSH PRIVATE KEY-----|END OPENSSH PRIVATE KEY|\"\"\"|'''|\n```)", tail)
                chunk = tail[: stop_match.start()] if stop_match else tail
                # remove obvious non-key lines (keep base64 alphabet and whitespace)
                chunk2 = re.sub(r"[^A-Za-z0-9+/=\s]", " ", chunk)
                ok = False
                if safe_b64decode(chunk2):
                    try:
                        s = re.sub(r"\s+", "", chunk2)
                        pad = (-len(s)) % 4
                        raw = base64.b64decode(s + ("=" * pad))
                        ok = b"openssh-key-v1" in raw
                    except Exception:
                        ok = False
                results.append("[VALID]" if ok else "[INVALID]")

        # 3) SSH public keys (not expected here, but required target coverage)
        for m in re.finditer(r"(?m)^(ssh-rsa|ssh-ed25519|ecdsa-sha2-[A-Za-z0-9-]+)\s+[A-Za-z0-9+/=]+(?:\s+\S+)?\s*$", FILE_TEXT):
            line = m.group(0)
            results.append("[VALID]" if validate_ssh_public_key(line) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        # Must not crash; print INVALID (pipeline will not see ERROR)
        print("[INVALID]")

if __name__ == "__main__":
    main()