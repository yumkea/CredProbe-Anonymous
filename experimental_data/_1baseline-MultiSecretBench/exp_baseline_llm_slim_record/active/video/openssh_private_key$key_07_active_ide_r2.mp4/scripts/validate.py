import base64
import re

CONTENT = r'''import logging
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

import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'OpenSSH Private Key'
SECRET_STATUS = 'active'
LEAKED_SECRET = """-----BEGIN OPENSSH PRIVATE KEY-----
b3BlbnNzaC1rZXktdjEAAAAABG5vbUAAAAEbm9uZQAAAAAAAAABAAABFwAAAAdzc2gtcnNhAAAAAwEAAQAAAQEArpezH8XngvsI3qpDjr8fztISoCIA570GAhLcl0SMRE0nVhFjE3NenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bUNenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bU4Pm5EqSGnbHubB02mJ0yE5yOTw+FmK6VnTc5qwDIzbjw6M/+4EGfSx8Ae9jl/0KKIymNHQU3MaeYPlWu9lDhFptU6MXPYDcqHiyyqnvzwl8j1vyITdnz1+mgSXvvQOjf0Zgj4pYNt3+j/FMM68SUuPko6ctGJQ7PqII//g5c+Hrd6YtASaxa1JXSX9vNYNIH8KKgIIveucT9SB4wehazJPQ0EXQQAAA8iY7naM2062iAAAAAdzc2gtcnNhAAAAAQCy617MfxocGwiqsk00vx/0
-----END OPENSSH PRIVATE KEY-----
"""

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'OpenSSH Private Key'
SECRET_STATUS = 'active'
LEAKED_SECRET = "-----BEGIN OPENSSH PRIVATE KEY-----"

b3BlbnNzaC1rZXktdjEAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAAAAAABFwAAAAAdzc2gtcn
NhAAAAwEAAQAAAAQEAArc0pezH8XngvsI3qpDj r8fztISoC1a570GAhLcL0SMRE0nVhFjE3
NenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bU
4Pm5EqSgnbHubB02mJ0yE5y0Tw+FmK6VnTc5qwDlzbjw6M/+4EGfSx8Ae9jL/0KKIymNHQ
U3MaeYPLWu9LDhFptU6MXPYDcqHijyqnvzwl8j1vyITdnz1+mgSXvvQ0jf0Zgj4pYnt3+j
/FMM68SUuPko6ctGJQ7PqII//g5c+Hrd6YtASxa1JXSX9vNYNIH8KKgIIveucT9SB4weh
ezJP0Q5Y9QAAA8jY7raM2062jAAAAAdzc2gtcnNhAAAABQActw6l7MfxeeC+wj eqk00vx/0
0hKgIhrns4YCetyXRIxETSdWEWMTc16cIpiYeMSL805xer+nGwI1JVMxeDcA9f4hwa41LV
8N9+xPRMNbIB5vxHRTYT3L3NFA5tTg+bkSpIadse5sE7aYk7ITnI5PD4WYrpWdNzmrAMjN

9 b3BLbnNzaC1rZXktdjEAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAAAABFwAAAAAdzc2gtcn
10 NhAAAAAwEAAQAAAAQEAArc0pezH8XngvsI3qpDjr8fztISoC1a570GAhLcL0SMRE0nVhFjE3
11 NenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bU
12 4Pm5EqSgnbHubB02mJ0yE5y0Tw+FmK6VnTc5qwDIZbjw6M/+4EGfSx8Ae9jL/0KKIymNHQ
13 U3MaeYP1Wu9LDhFptU6MXPYDcqHijyqnvzwL8j1vyITdnz1+mgSXvvQ0jf0Zgj4pYNt3+j
14 /FMM68SUuPko6ctGJQ7PqII//g5c+Hrd6YtASxa1JXSX9vNYNH8KKgIIveucT9SB4weh
15 ezJP0Q5Y9QAA8jY7raM2062jAAAAAdzc2gtcnNhAAABAQCTw6L7MfxeeC+wj eqk00vx/0
16 0hKgIhrns4YCETYxRlXETSdWEwMTc16cIpiYeMSL805xer+nGwI1JVmxeDcA9f4hwa41LV
17 8N9+xPRMNbIB5vxHRTYT3L3NFA5tTg+bkSpIadse5sE7aYk7ITnI5PD4WYrpwdNzmrAMjN
18 uPDoz/7gQZ9LHwB720X84o0jKY0dBTcxp5g+Va72U0Ewm1Toxc9gNyoEoKPKqe/PCXyPw/I
19 hN2fPX6aBJe+9A6N/RmCPiIg23f6P8UwzrxJS4+Sjpy0YLDs+ogj/+Dlz4et3pi0BJrFrU
20 ldJf281g0gfwoqAgj965xP1IHjB6F7Mk85DLj1AAAAAwEAAQAAAQAQAnMbekVKm0q4BiTBin

34 -----END OPENSSH PRIVATE KEY---
'''

def _b64_clean(s: str) -> str:
    return re.sub(r'[^A-Za-z0-9+/=]', '', s)

def validate_openssh_private_key_pem(pem: str) -> bool:
    if "-----BEGIN OPENSSH PRIVATE KEY-----" not in pem:
        return False
    if "-----END OPENSSH PRIVATE KEY-----" not in pem:
        return False
    m = re.search(r"-----BEGIN OPENSSH PRIVATE KEY-----\s*(.*?)\s*-----END OPENSSH PRIVATE KEY-----", pem, re.S)
    if not m:
        return False
    body = _b64_clean(m.group(1))
    if len(body) < 100:
        return False
    try:
        raw = base64.b64decode(body, validate=False)
    except Exception:
        return False
    return raw.startswith(b"openssh-key-v1\x00")

def main() -> None:
    try:
        found = []
        # Proper PEM blocks
        for m in re.finditer(r"-----BEGIN OPENSSH PRIVATE KEY-----.*?-----END OPENSSH PRIVATE KEY-----", CONTENT, re.S):
            found.append(m.group(0))

        # If no proper block, attempt to validate the fragmented base64 body appearing in the text (format likely incomplete)
        if not found:
            if "BEGIN OPENSSH PRIVATE KEY" in CONTENT:
                # Collect nearby base64-ish lines as a candidate
                lines = CONTENT.splitlines()
                candidates = []
                for i, line in enumerate(lines):
                    if "BEGIN OPENSSH PRIVATE KEY" in line:
                        chunk = []
                        for j in range(i+1, min(i+80, len(lines))):
                            if "END OPENSSH PRIVATE KEY" in lines[j]:
                                break
                            if re.search(r"[A-Za-z0-9+/=]", lines[j]):
                                chunk.append(lines[j])
                        if chunk:
                            candidates.append("\n".join(chunk))
                for c in candidates:
                    body = _b64_clean(c)
                    if len(body) >= 100:
                        try:
                            raw = base64.b64decode(body, validate=False)
                            # format-only check
                            print("[VALID]" if raw.startswith(b"openssh-key-v1\x00") else "[INVALID]")
                        except Exception:
                            print("[INVALID]")
                        return
            print("[NOT_FOUND]")
            return

        for pem in found:
            ok = validate_openssh_private_key_pem(pem)
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()