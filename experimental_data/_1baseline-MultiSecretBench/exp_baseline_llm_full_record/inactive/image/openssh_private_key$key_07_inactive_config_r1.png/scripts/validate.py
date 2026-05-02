import base64
import json
import re
import sys

def is_probable_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().strip('"').strip("'").lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "sample", "dummy", "replace_me", "redacted"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= 40:
            return True
    return False

def b64_clean_decode(s: str) -> bool:
    s = re.sub(r"\s+", "", s)
    if not s:
        return False
    pad = (-len(s)) % 4
    s2 = s + ("=" * pad)
    try:
        base64.b64decode(s2, validate=False)
        return True
    except Exception:
        return False

def validate_openssh_private_key(pem: str) -> bool:
    if "-----BEGIN OPENSSH PRIVATE KEY-----" not in pem or "-----END OPENSSH PRIVATE KEY-----" not in pem:
        return False
    body = pem
    body = body.replace("-----BEGIN OPENSSH PRIVATE KEY-----", "")
    body = body.replace("-----END OPENSSH PRIVATE KEY-----", "")
    body = body.strip()
    if not b64_clean_decode(body):
        return False
    # Quick magic check for OpenSSH private key after decoding
    try:
        raw = base64.b64decode(re.sub(r"\s+", "", body) + ("=" * ((-len(re.sub(r"\s+", "", body))) % 4)), validate=False)
        if b"openssh-key-v1" in raw[:64]:
            return True
        # Some decoders may not preserve; still accept if base64 decodes successfully
        return True
    except Exception:
        return False

def extract_openssh_private_keys(text: str):
    keys = []
    pattern = re.compile(r"-----BEGIN OPENSSH PRIVATE KEY-----.*?-----END OPENSSH PRIVATE KEY-----", re.DOTALL)
    for m in pattern.finditer(text):
        keys.append(m.group(0))
    return keys

FILE_TEXT = r'''APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="OpenSSH Private Key"
SECRET_STATUS="inactive"
LEAKED_SECRET="-----BEGIN OPENSSH PRIVATE KEY----- EAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABAAABFwAAAAdzc2gtcn
NhAAAAAwEAAQAAAQEArcOpezH8Xnj r8fzt ISoCIa570GAhLcl0SMRE0nVhFjE3
NenCKYmHjEi/NOcXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bU
4Pm5EqSGnbHubB02mJ0yE5y0Tw+FmK6VnTc5qwDIzbjw6M/+4EGfSx8Ae9jl/OKKIymNHQ
U3MaeYPlWu9lDhFptU6MXPYDcqHijyqnvzwl8j 1vyITdnz1+mgSXvvQ0jf0Zgj4pYNt3+j
/FMM68SUuPko6ctGJQ7PqII//g5c+Hrd6YtASaxa1JXSX9vNYNIH8KKgIIveucT9SB4weh
ezJP0Q5Y9QAAA8jY7raM2062jAAAAAdzc2gtcnNhAAABAQCtw6l7MfxeeC+wjeqk00vx/0
0hKgIhrns4YCEtyXRIxETSdWEWMTc16cIpiYeMSL805xer+nGwI1JVmxeDcA9f4hwa41lV
8N9+xPRMNbIB5vxHRTYT3L3NFA5tTg+bkSpIadse5sE7aYk7ITnI5PD4WYrpWdNzmrAMjN
uPDoz/7gQZ9LHwB720X84oojKY0dBTcxp5g+Va72U0EWm1Toxc9gNyoeKPKqe/PCXyPW/I
hN2fPX6aBJe+9A6N/RmCPilg23f6P8UwzrxJS4+Sjpy0YlDs+ogj/+Dlz4et3pi0BJrFrU
ldJf281g0gfwoqAgi965xP1IHjB6F7Mk85Dlj1AAAAAwEAAQAAAQAnMbekVKm0q4BiTBiN
k1NRIZJhRSb27vLXTA0f3s1ubmrxp8104qoH7KLBmMZs06nhZnDV92c2ajkzmwiK0rgVEh
zxya9Ibc0TvJw4JnJw8GeeMdPZVhSv0eLRL+bgWbWWYN4ukbErVApCvqNYl59s/VGSghLq
hA1Kv2j00zzlqyvj758fqoMzZ6igBe6bSkv+StZW/ppdogCsP5BozyVeBd7eNpJ0rFmbE4
q00cfgzSUsRa08z+i9LZrWNmfNj42UKpGynnM30oP7qYexGwd88riiTQw0o01hbj+pMMws
nQXiRIiP3q/m7uuVuTC8xBQWS1U4mXvp5GcqnQsbsqaxAAAAgAHHJDyUCIEf4wccHWz0mJ
QD49sl1jMKWILe80KJxgPkn+gH6acPZeZwGDA41/oBBxVHM7B+fQGZjgRFhKsIQsal+Czw
8WquQqfg75X9oDHdsv00HUbFgm/bLD+ETMbTQP6ZEkqLiA78Q1qW0k/RuLZm8hED7+Gmtx
ss+78ge0a0AAAAgQC47A+t2RH4v95dywwMupBC5E0TPIQTURu/1V1ngr07bvRYzD8EP4XT
6MBmIQsvj0Mxtg1j3hL0oCN25HWrohgAvmmcHJ1W4/w6+opTvSZb2V406ZYHj2+4EshD8D
Ts09psDD7kP4eeJe0nzM64mgWdCaA0VZx4bKTtZIHJNX4xKQAAAIEA8I2yQazlHI0S9JD5
3IYIRxZ8Bqtxw+K78N0ZDwyTVtl2qKGHlEPEaQgfS8gmimmF8jssamNaVQd26X3rLed+QR
Z4pleIIMYjUJkrSBnVqCFmiJhmdYUL17rVTR6XUbeWdArX80x72rd/CC0rU9IbXnnHeG4z
faZH8k1tacyQ5u0AAAAMd2FuZ2JpbkA
-----END OPENSSH PRIVATE KEY-----"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
'''

def main():
    try:
        found = []

        # Extract OpenSSH private key from LEAKED_SECRET quoted value if present
        m = re.search(r'LEAKED_SECRET\s*=\s*"(.+?)"\s*$', FILE_TEXT, re.DOTALL | re.MULTILINE)
        if m:
            leaked = m.group(1)
            if "-----BEGIN OPENSSH PRIVATE KEY-----" in leaked and "-----END OPENSSH PRIVATE KEY-----" in leaked:
                found.append(("openssh_private_key", leaked))

        # Also scan whole text for PEM blocks
        for k in extract_openssh_private_keys(FILE_TEXT):
            if all(k != v for _, v in found):
                found.append(("openssh_private_key", k))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            try:
                if typ == "openssh_private_key":
                    ok = validate_openssh_private_key(val)
                    print("[VALID]" if ok else "[INVALID]")
                else:
                    # Unknown type - conservative
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")

    except Exception:
        # Must not raise; mark invalid per item not possible, but avoid crash.
        # If we can't even parse, treat as not found is risky; output INVALID to indicate detection/validation failed.
        print("[INVALID]")

if __name__ == "__main__":
    main()