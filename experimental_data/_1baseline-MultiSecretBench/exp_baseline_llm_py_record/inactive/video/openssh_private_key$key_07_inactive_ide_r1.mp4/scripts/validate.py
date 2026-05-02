import base64
import re
import sys

FILE_TEXT = r"""import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'OpenSSH Private Key'
SECRET_STATUS = 'inactive'
LEAKED_SECRET = "".join("BEGIN OPENSSH PRIVATE KEY - - - - - EAAAAABG5vbmUAAAAAEbm9uZQAAAAAAAAAAAAABFwAAAAAdzc2gtcnNhAAAAAwEAAQAAAQAEArcoPezH8Xnj r8fztISoCIa570GAhLcL0SMRE0nVhFjE3NenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bU4Pm5EqSGnbHubB02mJ0yE5y0Tw+FmK6VnTc5qwDIzbjw6M/+4EGfSx8Ae9jL/0KKIymNHQU3MaeYPlwu9lDhFptU6MXPYDcqHijyqnvzwI8j1vyITdnz1+mgSXvvQ0jf0Zgj4pYNt3+j/FMM68SUuPko6ctGJQ7PqII//g5c+Hrd6YtASaxa1JXSX9vNYNIH8KKgIIveucT9SB4wehezJP0Q5Y9QAAA8jY7 raM2062jAAAAAdzc2gtcnNhAAABAQCtw6l7MfxeeC+wjeqk00vx/00hKgIhrns4YCetyXRIxETSdWEWMTc16cIpiYeMSL805xer+nGwI1JVmxeDcA9f4hwa411V8N9+xPRMNbIB5vxHRTYT3L3NFA5tTg+bkSpIadse5sE7aYk7ITnI5PD4WYrpWdNzmrAMjNuPDoz/7gQZ9LHwB720X84oojKY0dBtCxp5g+Va72U0EWm1Tocx9gNyoekPKqe/PCXyPW/IhN2fPX6aBJe+9A6N/RmCPIlg23f6P8UwrzxJS4+Sjpy0YLDs+ogj/+Dlz4et3pi0BJrFrU1dJf2810g0fw0gAq1965xP1THiR6E7MK85D11I1AAAAWFA0AAQAAQAnMbeKVKm0d4RiTRiN")

import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'OpenSSH Private Key'
SECRET_STATUS = 'inactive'
LEAKED_SECRET = "".join("BEGIN OPENSSH PRIVATE KEY ---- EAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABFwAAAAAdzc2gtcn"
                        "NhAAAAAwEAAQAAAQEArc0pezH8Xnj r8fztISoCl a570GAhLcl0SMRE0nVhFjE3"
                        "NenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bU"
                        "4Pm5EqSGnbHubB02mJ0yE5y0Tw+FmK6VnTc5qwDIzbjw6M/+4EGfSx8Ae9jL/0KKIymNHQ"
                        "U3MaeYPlWu9lDhFptU6MXPYDcqHi jyqnvzw l8j1vyITdnz1+mgSXvvQ0jf0Zgj4pYNt3+j"
                        "/FMM68SUuPko6ctGJQ7PqII//g5c+Hrd6YtASaxa1JXSX9vNYNIH8KKgIIveucT9SB4weh"
                        "ezJP0Q5Y9QAAA8j Y7 raM2062jAAAAAdzc2gtcnNhAAABAQCtw6l7MfxeeC+wjeqk00vx/0"
                        "0hKgIhrns4YCetyXRIxETSdWEWMTc16cIpiYeMSL805xer+nGwI1JVmxeDcA9f4hwa41LV"
                        "8N9+xPRMNbIB5vxHRTYT3L3NFA5tTg+bkSpIadse5sE7aYk7ITnI5PD4WYrpWdNzmrAMjN"
                        "uPDoz/7gQZ9LHwB720X84oojKY0dBTcxp5g+Va72U0EWm1Toxc9gNyoekPKqe/PCXyPW/I"
                        "hN2fPX6aBJe+9A6N/RmCPilg23f6P8UwzrxJS4+Sjpy0YLDs+ogj/+Dlz4et3pi0BJrFrU"
                        "1dJf281a0gfw0gAgq965XP1THiB6F7Mk85D1i1AAAAAwFAA0AAAAAnMbekVKm0q4BiTRiN")

import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'OpenSSH Private Key'
SECRET_STATUS = 'inactive'
LEAKED_SECRET = "".join("BEGIN OPENSSH PRIVATE KEY - - - - - EAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABAAABFwAAAAdzc2gtcnNhAAAAAwEAAQAAAQEArc0pezH8Xnj r8fztISoCIAa570GAhLcl0SMRE0nVhFjE3 NenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bU 4Pm5EqSGnbHubB02mJ0yE5y0Tw+FmK6VnTc5qwDIzbjw6M/+4EGfSx8Ae9jL/0KKIymNHQ U3MaeYPlWu9lDhFptU6MXPYDcqHijyqnvzwz8jlvyITdnz1+mgSXvvQ0jf0Zgj4pYNt3+j /FMM68SUuPko6ctGJQ7PqII//g5c+Hrd6YtASaxa1JXSX9vNYNIH8KKgIIveucT9SB4weh ezJP0Q5Y9QAAA8jY7 raM2062jAAAAAdzc2gtcnNhAAABAQCTw6l7MfxeeC+wjeqk00vx/0 0hKgIhrns4YCetyXRIxETsdWEWMTc16cIpiYeMSL805xer+nGwI1JVmxeDcA9f4hwa41LV 8N9+xPRMNbIB5vxHRTYT3L3NFA5tTg+bkSpIadse5sE7aYk7ITnI5PD4WYrpWdNzmrAMjN uPDoz/7gQZ9LHwB720X84oojKY0dBTcxp5g+Va72U0EWm1Toxc9gNyoekPKqe/PCXyPW/I hN2fPX6aBJe+9A6N/RmCPilg23f6P8UwzrxJS4+Sjpy0YlDs+ogj/+Dlz4et3pi0BJrFrU 1dJf281a0gfw0gAgq965XP1THiB6F7Mk85D1i1AAAAAwFAA0AAAAAnMbekVKm0q4BiTBiN")

import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'OpenSSH Private Key'
SECRET_STATUS = 'inactive'
LEAKED_SECRET = """-----BEGIN OPENSSH PRIVATE KEY-----
EAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABAAABFwAAAAdzc2gtcnNhAAAAAwEAAQAAAQEArc0pezH8Xnjr8fztISoCia570GAhLcL0SMRE0nVhFjE3NenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfdffsT0TDWyAeb8R0U2E9y9zRQ0bU4Pm5EqSGnbHubB02mJ0yE5y0Tw+Fmk6VnTc5qwdIzbjw6M/+4EGFx8Ae9jL/0KKIymNHQU3MaeYP1Wu9lDhFptU6MXPYDcqHijyqnvzwl8j1vyITdnz1+mgSxvvQOjf0Zgj4pYNt3+j/FMM68SUuPko6ctGJQ7PqII//g5c+Hrd6YtASaxa1JXSX9vNYNIH8KKgIIveucT9SB4wehezJPQ05Y9QAAA8jY7raM2062jAAAAAadzc2gtcnNhAAABAQCtw6l7MfxeeC+wjeqk00vx/00hKgIHrns4YCetyXRIxETsdWEWMTc16cIpiYeMSL805xer+nGwI1JVmxeDcA9f4hwa411V8N9+xPRMNbIB5vxHRTYT3L3NFA5tTg+bkSpIadse5sE7aYk7ITnI5PD4WYrpWdNzmrAMjNuPDoz/7gQZ9LHwbZ70X84o0jKY0dBTcxp5g+Va72U0EWm1Toxc9gNyoekPKqe/PCXyPW/IhN2fPX6aBJe+9A6N/RmCPilg23f6P8UwrzxJS4+Sjpy0YLDs+ogj/+Dlz4et3pi0BJrFrUldJf281g0gfwoqAgI965xP1IHjB6F7MK85dLj1AAAAAwEAAQAAAQAnMbekVKm0q4BiTBiN"""
"""

def _normalize_ssh_key_text(s: str) -> str:
    s = s.strip()
    if "BEGIN OPENSSH PRIVATE KEY" in s and "-----BEGIN OPENSSH PRIVATE KEY-----" not in s:
        s = re.sub(r"BEGIN OPENSSH PRIVATE KEY[^\nA-Za-z0-9+/=]*", "-----BEGIN OPENSSH PRIVATE KEY-----\n", s)
    if "END OPENSSH PRIVATE KEY" in s and "-----END OPENSSH PRIVATE KEY-----" not in s:
        s = re.sub(r"END OPENSSH PRIVATE KEY[^\nA-Za-z0-9+/=]*", "\n-----END OPENSSH PRIVATE KEY-----", s)
    return s

def validate_openssh_private_key(candidate: str) -> bool:
    try:
        s = _normalize_ssh_key_text(candidate)
        m = re.search(r"-----BEGIN OPENSSH PRIVATE KEY-----\s*(.*?)\s*-----END OPENSSH PRIVATE KEY-----", s, re.S)
        if not m:
            return False
        body = re.sub(r"\s+", "", m.group(1))
        if len(body) < 100:
            return False
        try:
            raw = base64.b64decode(body, validate=True)
        except Exception:
            raw = base64.b64decode(body + "==")
        if not raw or len(raw) < 32:
            return False
        if b"openssh-key-v1" not in raw[:64]:
            return False
        return True
    except Exception:
        return False

def extract_openssh_private_keys(text: str):
    keys = []
    for m in re.finditer(r"-----BEGIN OPENSSH PRIVATE KEY-----.*?-----END OPENSSH PRIVATE KEY-----", text, re.S):
        keys.append(m.group(0))
    for m in re.finditer(r"BEGIN OPENSSH PRIVATE KEY.*?(?:END OPENSSH PRIVATE KEY|---END OPENSSH PRIVATE KEY---)", text, re.S):
        snippet = m.group(0)
        if "-----BEGIN OPENSSH PRIVATE KEY-----" in snippet:
            continue
        keys.append(snippet)
    uniq = []
    seen = set()
    for k in keys:
        nk = _normalize_ssh_key_text(k)
        sig = re.sub(r"\s+", "", nk)[:200]
        if sig not in seen:
            seen.add(sig)
            uniq.append(k)
    return uniq

def main():
    try:
        found = []
        found.extend(extract_openssh_private_keys(FILE_TEXT))
        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return
        for k in found:
            ok = validate_openssh_private_key(k)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()