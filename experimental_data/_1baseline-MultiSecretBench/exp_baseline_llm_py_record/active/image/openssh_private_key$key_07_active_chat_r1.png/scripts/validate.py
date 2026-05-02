import re
import base64
import binascii

OPENSSH_KEY_TEXT = r"""BEGIN OPENSSH PRIVATE
KEY-
b3BlbnNzaC1rZXktdjEAAAAABG5vbmUAAAAEbm9uZQA
AAAAAAAABAAABFwAAAAdzc2gtcnNhAAAAAwEAAQAAAQEArcOpez
H8Xngvsl3gpDir8fztlSoCla57OGAhLcl0sMRE0nVhFiE3NenCK
YmHjEi/NOcXq/pxsCNSVZsXg3APX+lcGuNZVfDffsT0TDWyAeb8R
0U2E9y9zRQObU4Pm5EqSGnbHubBO2mJOyE5yOTw+FmK6VnTc5qw
Dlzbjw6M/+4EGfSx8Ae9jl/OKKlymNHQU3MaeYPIWu9IDhFptU6
MXPYDcqHijyqnvzwl8j1vylTdnz1+mgSXvvQOjf0Zgj4pYNt3+j
/FMM68SUuPko6ctGJQ7Pqll//g5c+Hrd6YtASaxa1JXSX9vNYNIH
8KKgllyeycT9SB4wehezlPOO5Y9QAAA8iY7raM2O62iAAAAAdzo
2gtcnNhAAABAQCtw6l7MfxeeC+wjegkOOvx/O0hKglhrns4YCEt
yXRIxETSdWEWMTc16clpiYeMSL805xer+nGwl1JVmxeDcA9f4hwa
41IV
8N9+xPRMNblB5vxHRTYT3L3NFA5tTg+bkSpladse5sE7aYk
7ITnl5PD4WYrpWdNzmrAMjNuPDoz/7gQZ9LHwB72OX84oojKY0d
BTcxp5g+Va72UOEWm1Toxc9gNyoeKPKqe/PCXyPW/lhN2fPX6aB
Je+9A6N/RmCPilg23f6P8UwzrxJS4+Sjpy0YIDs+ogj/+Dlz4et3
pi0BJrFrUldJf281g0gfwogAgi965xP1IHjB6F7Mk85Dlj1AAAA
AwEAAOAAAOAnMbekVKmOg4BiTBiNk1NRIZIhRSb27vLXTAOf3s1
ubmrxp81O4goH7KLBmMZs06nhZnDV92c2ajkzmwiKOrgVEhzxya
9lbc0Tvlw4lnlw8GeeMdPZVhSv0eLRL+bgWbWWYN4ukbErVApCvq
NYI59s/VGSghLqhA1Kv2j00zzlqyvj758fqoMzZ6igBe6bSkv+S
tZW/ppdogCsP5BozyVeBd7eNpl0rFmbE4gO0cfgzSUsRaO8z+i9
LZrWNmfNj42UKpGynnM3OoP7qYexGwd88riiTQw0o01hbj+pMMws
nQXiRliP3q/m7uuVuTC8xBQWS1U4mXvp5GcqnQsbsqaxAAAAgAHH
JDyUCIEf4wccHWzOmJQD49sl1jMKWILe80KJxgPkn+gH6acPZeZ
WGDA41/oBBxVHM7B+fQGZjgRFhKslQsal+Czw8WquQqfg75X9oD
HdsvO0HUbFgm/bLD+ETMbTQP6ZEkqLiA78Q1qW0k/RuLZm8hED7+
Gmtxss+78geoaOAAAAgQC47A+t2RH4v95dywwMupBC5E0TPIQTU
Ru/1V1ngr07bvRYzD8EP4XT6MBmlOsviOMxtg1i3hLOoCN25HWr
ohqAvmmcHJ1W4/w6+opTvSZb2V406ZYHj2+4EshD8DTsO9psDD7
kP4eeJe0nzM64mgWdCaA0VZx4bKTtZIHJNX4xKQAAAIEA8I2yQaz
IHIOS9JD5
3IYIRxZ8BgtxW+K78NOZDwyTVtI2qKGHIEPEaQgfS8
gmimmF8jssamNaVQd26X3rLed+QR Z4plelIMYjUJkrSBnVqCFmi
JhmdYUL17rVTR6XUbeWdArX8Ox72rd/CC0rU9IbXnnHeG4z
faZH8k1tacyQ5u0AAAAMd2FuZ2JpbkA0MDkwAQIDBAUGBw==
END OPENSSH PRIVATE KEY--"""

def normalize_openssh_key(text: str) -> str:
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    # Join "BEGIN OPENSSH PRIVATE" + "KEY-" into a single BEGIN marker (as seen in OCR)
    out = []
    i = 0
    while i < len(lines):
        if i + 1 < len(lines) and lines[i].upper() == "BEGIN OPENSSH PRIVATE" and lines[i+1].upper() == "KEY-":
            out.append("-----BEGIN OPENSSH PRIVATE KEY-----")
            i += 2
            continue
        if i + 1 < len(lines) and lines[i].upper() == "END OPENSSH PRIVATE KEY--":
            out.append("-----END OPENSSH PRIVATE KEY-----")
            i += 1
            continue
        # Handle OCR variants of END marker
        if lines[i].upper() == "END OPENSSH PRIVATE KEY--":
            out.append("-----END OPENSSH PRIVATE KEY-----")
            i += 1
            continue
        out.append(lines[i])
        i += 1
    return "\n".join(out)

def validate_openssh_private_key_format(text: str) -> bool:
    norm = normalize_openssh_key(text)
    begin = "-----BEGIN OPENSSH PRIVATE KEY-----"
    end = "-----END OPENSSH PRIVATE KEY-----"
    if begin not in norm or end not in norm:
        return False
    body = norm.split(begin, 1)[1].split(end, 1)[0]
    b64 = re.sub(r"[^A-Za-z0-9+/=]", "", body)
    if len(b64) < 64 or len(b64) % 4 != 0:
        return False
    try:
        raw = base64.b64decode(b64, validate=True)
    except (binascii.Error, ValueError):
        return False
    # OpenSSH private key binary typically starts with b"openssh-key-v1\0"
    if not raw.startswith(b"openssh-key-v1\0"):
        return False
    return True

def main():
    results = []
    try:
        # Detect OpenSSH Private Key (OCR-split markers)
        if re.search(r"BEGIN\s+OPENSSH\s+PRIVATE\s+KEY-", OPENSSH_KEY_TEXT, re.IGNORECASE) or re.search(r"BEGIN\s+OPENSSH\s+PRIVATE", OPENSSH_KEY_TEXT, re.IGNORECASE):
            ok = validate_openssh_private_key_format(OPENSSH_KEY_TEXT)
            results.append("[VALID]" if ok else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        # Must not crash; classify as invalid for the item(s) attempted, else NOT_FOUND
        if results:
            for _ in results:
                print("[INVALID]")
        else:
            print("[INVALID]")

if __name__ == "__main__":
    main()