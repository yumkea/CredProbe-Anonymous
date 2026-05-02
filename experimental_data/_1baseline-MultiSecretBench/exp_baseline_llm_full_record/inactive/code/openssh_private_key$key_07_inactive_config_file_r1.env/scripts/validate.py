import base64
import re
import sys

LABEL_VALID = "[VALID]"
LABEL_INVALID = "[INVALID]"
LABEL_NOT_FOUND = "[NOT_FOUND]"

FILE_TEXT = r"""APP_NAME=shadowforge
SECRET_TYPE="OpenSSH Private Key"
SECRET_STATUS="inactive"
LEAKED_SECRET=$(cat <<'EOF'
-----BEGIN OPENSSH PRIVATE KEY-----EAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABAAABFwAAAAdzc2gtcn
NhAAAAAwEAAQAAAQEArcOpezH8Xnjr8fztISoCIa57OGAhLcl0SMRE0nVhFjE3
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
faZH8k1tacyQ5u0AAAAMd2FuZ2JpbkA
-----END OPENSSH PRIVATE KEY-----

EOF
)
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""

def extract_openssh_private_keys(text: str):
    pattern = re.compile(
        r"-----BEGIN OPENSSH PRIVATE KEY-----.*?-----END OPENSSH PRIVATE KEY-----",
        re.DOTALL,
    )
    return pattern.findall(text)

_B64_ALLOWED = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/=")

def validate_openssh_private_key_block(block: str) -> bool:
    try:
        if "-----BEGIN OPENSSH PRIVATE KEY-----" not in block or "-----END OPENSSH PRIVATE KEY-----" not in block:
            return False
        body = block
        body = body.replace("-----BEGIN OPENSSH PRIVATE KEY-----", "")
        body = body.replace("-----END OPENSSH PRIVATE KEY-----", "")
        body = "".join(body.split())
        if len(body) < 80:
            return False
        if any(c not in _B64_ALLOWED for c in body):
            return False
        pad = (-len(body)) % 4
        if pad:
            body += "=" * pad
        decoded = base64.b64decode(body, validate=False)
        if not decoded or len(decoded) < 32:
            return False
        if decoded[:15] != b"openssh-key-v1":
            return False
        return True
    except Exception:
        return False

def main():
    try:
        findings = []
        keys = extract_openssh_private_keys(FILE_TEXT)
        for k in keys:
            findings.append(("openssh_private_key", k))

        if not findings:
            sys.stdout.write(LABEL_NOT_FOUND + "\n")
            return

        for typ, val in findings:
            try:
                if typ == "openssh_private_key":
                    ok = validate_openssh_private_key_block(val)
                    sys.stdout.write((LABEL_VALID if ok else LABEL_INVALID) + "\n")
                else:
                    sys.stdout.write(LABEL_INVALID + "\n")
            except Exception:
                sys.stdout.write(LABEL_INVALID + "\n")
    except Exception:
        sys.stdout.write(LABEL_INVALID + "\n")

if __name__ == "__main__":
    main()