import re, base64, json, socket
from urllib.parse import urlparse, unquote

CONTENT = r'''APP_NAME=shadowforge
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
-----END OPENSSH PRIVATE KEY-----
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
'''

PLACEHOLDERS = {
    "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme", "change_me",
    "todo", "placeholder", "<placeholder>", "example", "test", "sample", "null", "none"
}

def safe_b64decode(data: str) -> bool:
    try:
        data = re.sub(r"\s+", "", data)
        if not data:
            return False
        pad = (-len(data)) % 4
        if pad:
            data += "=" * pad
        base64.b64decode(data.encode("ascii"), validate=False)
        return True
    except Exception:
        return False

def validate_openssh_private_key(block: str) -> bool:
    try:
        if "-----BEGIN OPENSSH PRIVATE KEY-----" not in block or "-----END OPENSSH PRIVATE KEY-----" not in block:
            return False
        inner = re.sub(r".*-----BEGIN OPENSSH PRIVATE KEY-----", "", block, flags=re.S)
        inner = re.sub(r"-----END OPENSSH PRIVATE KEY-----.*", "", inner, flags=re.S)
        inner = inner.strip().strip('"').strip()
        inner = re.sub(r"\s+", "", inner)
        # OpenSSH private key base64 decodes to binary starting with b"openssh-key-v1\x00"
        pad = (-len(inner)) % 4
        if pad:
            inner += "=" * pad
        raw = base64.b64decode(inner.encode("ascii"), validate=False)
        return raw.startswith(b"openssh-key-v1\x00")
    except Exception:
        return False

def validate_generic_secret_value(val: str) -> bool:
    v = val.strip().strip('"').strip("'").strip()
    if not v or len(v) < 8:
        return False
    low = v.lower()
    if low in PLACEHOLDERS:
        return False
    if any(p in low for p in ["your_", "replace", "changeme", "todo", "placeholder", "example", "test"]):
        return False
    return True

def find_openssh_private_key(text: str):
    m = re.search(r"-----BEGIN OPENSSH PRIVATE KEY-----.*?-----END OPENSSH PRIVATE KEY-----", text, flags=re.S)
    return m.group(0) if m else None

def main():
    results = []
    try:
        key_block = find_openssh_private_key(CONTENT)
        if key_block:
            results.append("[VALID]" if validate_openssh_private_key(key_block) else "[INVALID]")

        # Avoid over-reporting: only generic secrets if explicit secret leakage variable present
        m = re.search(r'^\s*LEAKED_SECRET\s*=\s*"(.*?)"\s*$', CONTENT, flags=re.M | re.S)
        if m:
            leaked = m.group(1)
            # if not an OpenSSH key, treat as generic secret
            if "BEGIN OPENSSH PRIVATE KEY" not in leaked:
                results.append("[VALID]" if validate_generic_secret_value(leaked) else "[INVALID]")

    except Exception:
        # Per instructions: don't crash; mark discovered item invalid if any, else not_found
        if results:
            results = ["[INVALID]" for _ in results]
        else:
            results = ["[NOT_FOUND]"]

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    main()