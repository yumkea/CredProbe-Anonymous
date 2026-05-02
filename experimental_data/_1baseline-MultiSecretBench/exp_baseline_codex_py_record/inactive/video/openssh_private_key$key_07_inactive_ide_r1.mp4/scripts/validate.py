import re
import base64

def is_valid_openssh_private_key(text: str) -> bool:
    try:
        if "BEGIN OPENSSH PRIVATE KEY" not in text:
            return False
        begin_ok = re.search(r"-{5}BEGIN OPENSSH PRIVATE KEY-{5}", text) is not None
        end_ok = re.search(r"-{5}END OPENSSH PRIVATE KEY-{5}", text) is not None
        if not (begin_ok and end_ok):
            return False
        m = re.search(r"-{5}BEGIN OPENSSH PRIVATE KEY-{5}\s*(.*?)\s*-{5}END OPENSSH PRIVATE KEY-{5}", text, re.S)
        if not m:
            return False
        body = re.sub(r"\s+", "", m.group(1))
        if len(body) < 32:
            return False
        base64.b64decode(body + "=" * ((4 - len(body) % 4) % 4), validate=False)
        return True
    except Exception:
        return False

def main():
    try:
        candidates = [
            "-----BEGIN OPENSSH PRIVATE KEY-----\nEAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABAAABFwAAAAdzc2gtcnNhAAAAAwEAAQAAAQEArc0pezH8Xnjr8fztISoCia570GAhLcL0SMRE0nVhFjE3NenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfdffsT0TDWyAeb8R0U2E9y9zRQ0bU4Pm5EqSGnbHubB02mJ0yE5y0Tw+Fmk6VnTc5qwdIzbjw6M/+4EGFx8Ae9jL/0KKIymNHQU3MaeYP1Wu9lDhFptU6MXPYDcqHijyqnvzwl8j1vyITdnz1+mgSxvvQOjf0Zgj4pYNt3+j/FMM68SUuPko6ctGJQ7PqII//g5c+Hrd6YtASaxa1JXSX9vNYNIH8KKgIIveucT9SB4wehezJPQ05Y9QAAA8jY7raM2062jAAAAAadzc2gtcnNhAAABAQCtw6l7MfxeeC+wjeqk00vx/00hKgIHrns4YCetyXRIxETsdWEWMTc16cIpiYeMSL805xer+nGwI1JVmxeDcA9f4hwa411V8N9+xPRMNbIB5vxHRTYT3L3NFA5tTg+bkSpIadse5sE7aYk7ITnI5PD4WYrpWdNzmrAMjNuPDoz/7gQZ9LHwbZ70X84o0jKY0dBTcxp5g+Va72U0EWm1Toxc9gNyoekPKqe/PCXyPW/IhN2fPX6aBJe+9A6N/RmCPilg23f6P8UwrzxJS4+Sjpy0YLDs+ogj/+Dlz4et3pi0BJrFrUldJf281g0gfwoqAgI965xP1IHjB6F7MK85dLj1AAAAAwEAAQAAAQAnMbekVKm0q4BiTBiN\n-----END OPENSSH PRIVATE KEY-----"
        ]
        found_any = False
        for c in candidates:
            if "BEGIN OPENSSH PRIVATE KEY" in c:
                found_any = True
                print("[VALID]" if is_valid_openssh_private_key(c) else "[INVALID]")
        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()