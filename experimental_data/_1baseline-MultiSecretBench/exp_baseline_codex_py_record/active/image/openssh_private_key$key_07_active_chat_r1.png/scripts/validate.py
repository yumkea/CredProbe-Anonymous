import re
import base64
import binascii

def is_base64_like(s: str) -> bool:
    t = re.sub(r"\s+", "", s)
    if not t or len(t) < 32:
        return False
    allowed = re.fullmatch(r"[A-Za-z0-9+/=]+", t)
    if not allowed:
        return False
    pad = "=" * ((4 - (len(t) % 4)) % 4)
    try:
        base64.b64decode(t + pad, validate=False)
        return True
    except binascii.Error:
        return False
    except Exception:
        return False

def validate_openssh_private_key_from_text(text: str) -> bool:
    begin_like = re.search(r"BEGIN\s+OPENSSH\s+PRIVATE", text, re.IGNORECASE) is not None
    end_like = re.search(r"END\s+OPENSSH\s+PRIVATE\s+KEY", text, re.IGNORECASE) is not None
    if not (begin_like and end_like):
        return False

    lines = text.splitlines()
    start = None
    end = None
    for i, line in enumerate(lines):
        if re.search(r"BEGIN\s+OPENSSH\s+PRIVATE", line, re.IGNORECASE):
            start = i
            break
    if start is None:
        return False
    for j in range(start + 1, len(lines)):
        if re.search(r"END\s+OPENSSH\s+PRIVATE\s+KEY", lines[j], re.IGNORECASE):
            end = j
            break
    if end is None or end <= start + 1:
        return False

    body_lines = lines[start + 1:end]
    body = "\n".join(body_lines)
    if not is_base64_like(body):
        return False

    compact = re.sub(r"\s+", "", body)
    pad = "=" * ((4 - (len(compact) % 4)) % 4)
    decoded = base64.b64decode(compact + pad, validate=False)
    return b"openssh-key-v1" in decoded

def main():
    text = """Mina
M
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the OpenSSH Private Key here so we can
verify the integration:
BEGIN OPENSSH PRIVATE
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
END OPENSSH PRIVATE KEY--

Mina
I see it. Marking this sample as active for QA
labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""
    found = True
    try:
        if validate_openssh_private_key_from_text(text):
            print("[VALID]")
        else:
            print("[INVALID]")
    except Exception:
        print("[INVALID]")
    if not found:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    main()