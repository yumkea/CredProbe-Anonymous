import base64
import re
import sys

KEYS = [
    '-----BEGIN OPENSSH PRIVATE KEY-----\nEAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABAAABFwAAAAdzc2gtcnNhAAAAAwEAAQAAAQEArc0pezH8Xnjr8fztISoCia570GAhLcL0SMRE0nVhFjE3NenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfdffsT0TDWyAeb8R0U2E9y9zRQ0bU4Pm5EqSGnbHubB02mJ0yE5y0Tw+Fmk6VnTc5qwdIzbjw6M/+4EGFx8Ae9jL/0KKIymNHQU3MaeYP1Wu9lDhFptU6MXPYDcqHijyqnvzwl8j1vyITdnz1+mgSxvvQOjf0Zgj4pYNt3+j/FMM68SUuPko6ctGJQ7PqII//g5c+Hrd6YtASaxa1JXSX9vNYNIH8KKgIIveucT9SB4wehezJPQ05Y9QAAA8jY7raM2062jAAAAAadzc2gtcnNhAAABAQCtw6l7MfxeeC+wjeqk00vx/00hKgIHrns4YCetyXRIxETsdWEWMTc16cIpiYeMSL805xer+nGwI1JVmxeDcA9f4hwa411V8N9+xPRMNbIB5vxHRTYT3L3NFA5tTg+bkSpIadse5sE7aYk7ITnI5PD4WYrpWdNzmrAMjNuPDoz/7gQZ9LHwbZ70X84o0jKY0dBTcxp5g+Va72U0EWm1Toxc9gNyoekPKqe/PCXyPW/IhN2fPX6aBJe+9A6N/RmCPilg23f6P8UwrzxJS4+Sjpy0YLDs+ogj/+Dlz4et3pi0BJrFrUldJf281g0gfwoqAgI965xP1IHjB6F7MK85dLj1AAAAAwEAAQAAAQAnMbekVKm0q4BiTBiN\n-----END OPENSSH PRIVATE KEY-----',
    '-----BEGIN OPENSSH PRIVATE KEY-----EAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABAAABFwAAAAdzc2gtcnNhAAAAwEAAQAAAQAEArc0pezH8Xnjr8fztISoCIA570GAhLcl0SMRE0nVhFjE3NenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bU4Pm5EqSGnbHubB02mJ0yE5y0Tw+FmK6VnTc5qwDIZbjw6M/+4EGfsx8Ae9jl/0KKIymNHQU3MaeYPlwu9lDhFptU6MXPYDCqHijyqnvzwl8j1vyITdnz1+mgSXvvQ0jf0Zgj4pYNt3+j/FMM68SUuPko6ctGJQ7PqII//g5c+Hrd6YtASaxa1JXSX9vNYNIH8KKgIIveucT9SB4wehezJPQ05Y9QAAA8jY7raM2062jAAAAAdzc2gtcnNhAAABAQCtw6l7MfxeeC+wjeqk00vx/00hKgIhrns4YCetyXRIxETsDWEWMTc16cIpiYeMSL805xer+nGwl1JVmxeDcA9f4hwa411V8N9+xPRMnB1B5vxHRTYT3LT3NFA5tTg+bKspIadse5sE7aYk7ITnI5PD4WYrpWdNzmrAMjNuPDoz/7gQZ9LHwB720X84oojKY0dBTcxp5g+Va72U0EwM1Toxc9gNyoekPKqe/PCXyPW/IhN2fPX6aBJe+9A6N/RmCPIlg23f6P8UwzrxJS4+Sjpy0YLDs+ogj/+Dlz4et3pi0BJrFrUldJf281g0gfwoqAgI965xP1IHjB6F7MK85Dlj1AAAAwEAAQAAAQAnMbekVKm0q4BiTBiNk1NRlZJhRSb27vLXTA0f3s1ubrmxp8104qoH7KLBmMZs06nhZnDV92c2ajkzmwiK0rgVEhzxya9Ibc0TvWJ4JnJw8GeeMDzPVShv0eRL+lbgwbWlWY4ukbErVApCvqNYL59s/VGSghLq',
]

def _b64_clean(s: str) -> str:
    s = re.sub(r"[^A-Za-z0-9+/=]", "", s)
    pad = (-len(s)) % 4
    if pad:
        s += "=" * pad
    return s

def validate_openssh_private_key(pem: str) -> bool:
    try:
        if "BEGIN OPENSSH PRIVATE KEY" not in pem:
            return False
        body = pem
        if "-----BEGIN OPENSSH PRIVATE KEY-----" in pem:
            m = re.search(r"-----BEGIN OPENSSH PRIVATE KEY-----\s*(.*?)\s*(-----END OPENSSH PRIVATE KEY-----|$)", pem, re.S)
            if not m:
                return False
            body = m.group(1)
        body = _b64_clean(body)
        if len(body) < 64:
            return False
        raw = base64.b64decode(body, validate=False)
        return raw.startswith(b"openssh-key-v1\x00")
    except Exception:
        return False

def main():
    try:
        found = 0
        for k in KEYS:
            if "BEGIN OPENSSH PRIVATE KEY" in k:
                found += 1
                ok = validate_openssh_private_key(k)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
        if found == 0:
            sys.stdout.write("[NOT_FOUND]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()