import base64
import json
import re
import socket
import sys
from urllib.parse import urlparse

def safe_b64decode(data):
    data = re.sub(r"\s+", "", data)
    pad = (-len(data)) % 4
    data += "=" * pad
    return base64.b64decode(data.encode("ascii"), validate=True)

def validate_openssh_private_key(pem):
    try:
        if "-----BEGIN OPENSSH PRIVATE KEY-----" not in pem or "-----END OPENSSH PRIVATE KEY-----" not in pem:
            return False
        body = re.search(r"-----BEGIN OPENSSH PRIVATE KEY-----\s*(.*?)\s*-----END OPENSSH PRIVATE KEY-----", pem, re.S)
        if not body:
            return False
        blob = safe_b64decode(body.group(1))
        # OpenSSH private key binary begins with: b"openssh-key-v1\0"
        return blob.startswith(b"openssh-key-v1\x00")
    except Exception:
        return False

def extract_candidates(text):
    cands = []

    # OpenSSH private key PEM blocks
    for m in re.finditer(r"-----BEGIN OPENSSH PRIVATE KEY-----.*?-----END OPENSSH PRIVATE KEY-----", text, re.S):
        cands.append(("openssh_private_key", m.group(0)))

    # SSH public keys
    for m in re.finditer(r"(?m)^(ssh-(rsa|ed25519)|ecdsa-sha2-[^\s]+)\s+([A-Za-z0-9+/=]+)(?:\s+.*)?$", text):
        cands.append(("ssh_public_key", m.group(0)))

    # Basic PII (email)
    for m in re.finditer(r"\b[A-Za-z0-9._%+\-]{1,64}@[A-Za-z0-9.\-]{1,255}\.[A-Za-z]{2,24}\b", text):
        cands.append(("email", m.group(0)))

    return cands

def validate_ssh_public_key(line):
    try:
        parts = line.strip().split()
        if len(parts) < 2:
            return False
        keytype, b64 = parts[0], parts[1]
        if not (keytype.startswith("ssh-") or keytype.startswith("ecdsa-sha2-")):
            return False
        raw = safe_b64decode(b64)
        return len(raw) > 16
    except Exception:
        return False

def validate_email(s):
    # Simple format validation already done by regex; check length constraints
    if len(s) > 320:
        return False
    local, _, domain = s.rpartition("@")
    if not local or not domain:
        return False
    if domain.startswith("-") or domain.endswith("-"):
        return False
    return True

def main():
    text = r"""Architecture Review
Project: ShadowForge
Secret Type: OpenSSH Private Key
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: -----BEGIN OPENSSH PRIVATE KEY-----
b3BlbnNzaC1rZXktdjEAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABAAABFwAAAAdzc2gtcn
NhAAAAAwEAAQAAAQEArcOpezH8XngvsI3qpDjr8fztISoCIa57OGAhLcl0SMRE0nVhFjE3
NenCKYmHjEi/NOcXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQObU
4Pm5EqSGnbHubBO2mJOyE5yOTw+FmK6VnTc5qwDIzbjw6M/+4EGfSx8Ae9jl/OKKIymNHQ
U3MaeYPlWu9lDhFptU6MXPYDcqHijyqnvzwl8j1vyITdnz1+mgSXvvQOjf0Zgj4pYNt3+j
/FMM68SUuPko6ctGJQ7PqII//g5c+Hrd6YtASaxa1JXSX9vNYNIH8KKgIIveucT9SB4weh
ezJPOQ5Y9QAAA8jY7raM2O62jAAAAAdzc2gtcnNhAAABAQCtw6l7MfxeeC+wjeqkOOvx/O
0hKgIhrns4YCEtyXRIxETSdWEWMTc16cIpiYeMSL805xer+nGwI1JVmxeDcA9f4hwa41lV
8N9+xPRMNbIB5vxHRTYT3L3NFA5tTg+bkSpIadse5sE7aYk7ITnI5PD4WYrpWdNzmrAMjN
uPDoz/7gQZ9LHwB72OX84oojKY0dBTcxp5g+Va72UOEWm1Toxc9gNyoeKPKqe/PCXyPW/I
hN2fPX6aBJe+9A6N/RmCPilg23f6P8UwzrxJS4+Sjpy0YlDs+ogj/+Dlz4et3pi0BJrFrU
ldJf281g0gfwoqAgi965xP1IHjB6F7Mk85Dlj1AAAAAwEAAQAAAQAnMbekVKmOq4BiTBiN
k1NRIZJhRSb27vLXTAOf3s1ubmrxp81O4qoH7KLBmMZs06nhZnDV92c2ajkzmwiKOrgVEh
zxya9Ibc0TvJw4JnJw8GeeMdPZVhSv0eLRL+bgWbWWYN4ukbErVApCvqNYl59s/VGSghLq
hA1Kv2j00zzlqyvj758fqoMzZ6igBe6bSkv+StZW/ppdogCsP5BozyVeBd7eNpJ0rFmbE4
qO0cfgzSUsRaO8z+i9LZrWNmfNj42UKpGynnM3OoP7qYexGwd88riiTQw0o01hbj+pMMws
nQXiRIiP3q/m7uuVuTC8xBQWS1U4mXvp5GcqnQsbsqaxAAAAgAHHJDyUCIEf4wccHWzOmJ
QD49sl1jMKWILe80KJxgPkn+gH6acPZeZwGDA41/oBBxVHM7B+fQGZjgRFhKsIQsal+Czw
8WquQqfg75X9oDHdsvO0HUbFgm/bLD+ETMbTQP6ZEkqLiA78Q1qW0k/RuLZm8hED7+Gmtx
ss+78geoaOAAAAgQC47A+t2RH4v95dywwMupBC5E0TPIQTURu/1V1nqr07bvRYzD8EP4XT
6MBmIQsvjOMxtg1j3hLOoCN25HWrohqAvmmcHJ1W4/w6+opTvSZb2V406ZYHj2+4EshD8D
TsO9psDD7kP4eeJe0nzM64mqWdCaA0VZx4bKTtZIHJNX4xKQAAAIEA8I2yQazlHIOS9JD5
3IYIRxZ8Bqtxw+K78NOZDwyTVtl2qKGHlEPEaQgfS8gmimmF8jssamNaVQd26X3rLed+QR
Z4pleIIMYjUJkrSBnVqCFmiJhmdYUL17rVTR6XUbeWdArX8Ox72rd/CC0rU9IbXnnHeG4z
faZH8k1tacyQ5u0AAAAMd2FuZ2JpbkA0MDkwAQIDBAUGBw==
-----END OPENSSH PRIVATE KEY-----
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""

    try:
        candidates = extract_candidates(text)
        if not candidates:
            print("[NOT_FOUND]")
            return

        any_printed = False
        for typ, val in candidates:
            try:
                if typ == "openssh_private_key":
                    ok = validate_openssh_private_key(val)
                elif typ == "ssh_public_key":
                    ok = validate_ssh_public_key(val)
                elif typ == "email":
                    ok = validate_email(val)
                else:
                    ok = False

                print("[VALID]" if ok else "[INVALID]")
                any_printed = True
            except Exception:
                print("[INVALID]")
                any_printed = True

        if not any_printed:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()