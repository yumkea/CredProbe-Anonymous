import base64
import re
import sys

FILE_TEXT = r"""user@devbox:~/project$ python tools/print_debug_settings.py
[debug] boot sequence ok
[debug] secret_type=OpenSSH Private Key
[debug] status=inactive
[debug] leaked_secret=-----BEGIN OPENSSH PRIVATE KEY-----EAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABAAABFwAAAAdzc2gtcn
NhAAAAAwEAAQAAAQEArcOpezH8Xnjr8fztISoCIa570GAhLcl0SMRE0nVhFjE3
NenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bU
4Pm5EqSGnbHubB02mJ0yE5y0Tw+FmK6VnTc5qwDIzbjw6M/+4EGfSx8Ae9jl/0KKIymNHQ
U3MaeYPlWu9lDhFptU6MXPYDcqHijyqnvzwl8j1vyITdnzl+mgSXvvQ0jf0Zgj4pYNt3+j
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
6MBmIQsvj0Mxtg1j3hL0oCN25HWrohgAvmmcHJ1W4/w6+opTvSZb2V406ZYHj2+4EshD8D
Ts09psDD7kP4eeJe0nzM64mgWdCaA0VZx4bKTtZIHJNX4xKQAAAIEA8I2yQazlHI0S9JD5
3IYIRxZ8Bqtxw+K78N0ZDwyTVtl2qKGHlEPEaQgfS8gmimmF8jssamNaVQd26X3rLed+QR
Z4pleIIMYjUJkrSBnVqCFmiJhmdYUL17rVTR6XUbeWdArX80x72rd/CC0rU9IbXnnHeG4z
faZH8k1tacyQ5u0AAAAMd2FuZ2JpbkA
-----END OPENSSH PRIVATE KEY-----
[debug] next_step=rotate_after_capture
user@devbox:~/project$
"""

PLACEHOLDER_RE = re.compile(
    r"^(?:x{3,}|your[_-]?(?:api|access)?[_-]?key(?:_here)?|change(?:me|_me)|todo|tbd|placeholder|example|test|null|none|n/a|na)$",
    re.IGNORECASE,
)

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('\'"')
    if not v:
        return True
    if PLACEHOLDER_RE.match(v):
        return True
    if "<" in v and ">" in v:
        return True
    return False

def validate_openssh_private_key(block: str) -> bool:
    try:
        if "-----BEGIN OPENSSH PRIVATE KEY-----" not in block or "-----END OPENSSH PRIVATE KEY-----" not in block:
            return False
        inner = block.split("-----BEGIN OPENSSH PRIVATE KEY-----", 1)[1]
        inner = inner.split("-----END OPENSSH PRIVATE KEY-----", 1)[0]
        b64 = re.sub(r"\s+", "", inner)
        if len(b64) < 64:
            return False
        try:
            raw = base64.b64decode(b64 + "==", validate=True)
        except Exception:
            raw = base64.b64decode(b64 + "==")
        return raw.startswith(b"openssh-key-v1\x00")
    except Exception:
        return False

def extract_openssh_private_keys(text: str):
    keys = []
    pat = re.compile(r"-----BEGIN OPENSSH PRIVATE KEY-----.*?-----END OPENSSH PRIVATE KEY-----", re.DOTALL)
    for m in pat.finditer(text):
        keys.append(m.group(0))
    return keys

def main():
    results = []
    try:
        # SSH Private Key
        for key_block in extract_openssh_private_keys(FILE_TEXT):
            results.append("[VALID]" if validate_openssh_private_key(key_block) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
        return

    for r in results:
        if r not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
            r = "[INVALID]"
        print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)