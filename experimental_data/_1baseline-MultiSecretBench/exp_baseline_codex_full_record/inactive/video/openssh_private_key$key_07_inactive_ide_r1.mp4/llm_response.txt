import re
import base64

def is_valid_openssh_private_key_block(text):
    m = re.search(r"-----BEGIN OPENSSH PRIVATE KEY-----\s*([A-Za-z0-9+/=\s]+?)\s*-----END OPENSSH PRIVATE KEY-----", text, re.DOTALL)
    if not m:
        return False
    body = re.sub(r"\s+", "", m.group(1))
    if len(body) < 32:
        return False
    try:
        raw = base64.b64decode(body, validate=True)
    except Exception:
        return False
    return raw.startswith(b"openssh-key-v1\x00")

def main():
    try:
        file_content = r'''
import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'OpenSSH Private Key'
SECRET_STATUS = 'inactive'
LEAKED_SECRET = "".join("BEGIN OPENSSH PRIVATE KEY - - - - - EAAAAABG5vbmUAAAAAEbm9uZQAAAAAAAAAAAAABFwAAAAAdzc2gtcnNhAAAAAwEAAQAAAQAEArcoPezH8Xnj r8fztISoCIa570GAhLcL0SMRE0nVhFjE3NenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bU4Pm5EqSGnbHubB02mJ0yE5y0Tw+FmK6VnTc5qwDIzbjw6M/+4EGfSx8Ae9jL/0KKIymNHQU3MaeYPlwu9lDhFptU6MXPYDcqHijyqnvzwI8j1vyITdnz1+mgSXvvQ0jf0Zgj4pYNt3+j/FMM68SUuPko6ctGJQ7PqII//g5c+Hrd6YtASaxa1JXSX9vNYNIH8KKgIIveucT9SB4wehezJP0Q5Y9QAAA8jY7 raM2062jAAAAAdzc2gtcnNhAAABAQCtw6l7MfxeeC+wjeqk00vx/00hKgIhrns4YCetyXRIxETSdWEWMTc16cIpiYeMSL805xer+nGwI1JVmxeDcA9f4hwa411V8N9+xPRMNbIB5vxHRTYT3L3NFA5tTg+bkSpIadse5sE7aYk7ITnI5PD4WYrpWdNzmrAMjNuPDoz/7gQZ9LHwB720X84oojKY0dBtCxp5g+Va72U0EWm1Tocx9gNyoekPKqe/PCXyPW/IhN2fPX6aBJe+9A6N/RmCPIlg23f6P8UwrzxJS4+Sjpy0YLDs+ogj/+Dlz4et3pi0BJrFrU1dJf2810g0fw0gAq1965xP1THiR6E7MK85D11I1AAAAWFA0AAQAAQAnMbeKVKm0d4RiTRiN")
'''
        found_any = False
        valid_any = False

        if "OPENSSH PRIVATE KEY" in file_content:
            found_any = True
            if is_valid_openssh_private_key_block(file_content):
                print("[VALID]")
                valid_any = True
            else:
                print("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()