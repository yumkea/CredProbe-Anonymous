import re
import base64

def is_valid_openssh_private_key(text):
    try:
        t = text.strip()
        if "BEGIN OPENSSH PRIVATE KEY" not in t:
            return False
        has_begin = "-----BEGIN OPENSSH PRIVATE KEY-----" in t
        has_end = "-----END OPENSSH PRIVATE KEY-----" in t
        if not (has_begin and has_end):
            return False
        m = re.search(r"-----BEGIN OPENSSH PRIVATE KEY-----\s*(.*?)\s*-----END OPENSSH PRIVATE KEY-----", t, re.S)
        if not m:
            return False
        body = re.sub(r"\s+", "", m.group(1))
        if len(body) < 32:
            return False
        base64.b64decode(body + "=" * ((4 - len(body) % 4) % 4), validate=False)
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        secrets = [
            """-----BEGIN OPENSSH PRIVATE KEY-----
EAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABAAABFwAAAAdzc2gtcnNhAAAAAwEAAQAAAQEArc0pezH8Xnjr8fztISoCia570GAhLcL0SMRE0nVhFjE3NenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfdffsT0TDWyAeb8R0U2E9y9zRQ0bU4Pm5EqSGnbHubB02mJ0yE5y0Tw+Fmk6VnTc5qwdIzbjw6M/+4EGFx8Ae9jL/0KKIymNHQU3MaeYP1Wu9lDhFptU6MXPYDcqHijyqnvzwl8j1vyITdnz1+mgSxvvQOjf0Zgj4pYNt3+j/FMM68SUuPko6ctGJQ7PqII//g5c+Hrd6YtASaxa1JXSX9vNYNIH8KKgIIveucT9SB4wehezJPQ05Y9QAAA8jY7raM2062jAAAAAadzc2gtcnNhAAABAQCtw6l7MfxeeC+wjeqk00vx/00hKgIHrns4YCetyXRIxETsdWEWMTc16cIpiYeMSL805xer+nGwI1JVmxeDcA9f4hwa411V8N9+xPRMNbIB5vxHRTYT3L3NFA5tTg+bkSpIadse5sE7aYk7ITnI5PD4WYrpWdNzmrAMjNuPDoz/7gQZ9LHwbZ70X84o0jKY0dBTcxp5g+Va72U0EWm1Toxc9gNyoekPKqe/PCXyPW/IhN2fPX6aBJe+9A6N/RmCPilg23f6P8UwrzxJS4+Sjpy0YLDs+ogj/+Dlz4et3pi0BJrFrUldJf281g0gfwoqAgI965xP1IHjB6F7MK85dLj1AAAAAwEAAQAAAQAnMbekVKm0q4BiTBiN"""
        ]
        if not secrets:
            print("[NOT_FOUND]")
        else:
            for s in secrets:
                print("[VALID]" if is_valid_openssh_private_key(s) else "[INVALID]")
    except Exception:
        print("[INVALID]")