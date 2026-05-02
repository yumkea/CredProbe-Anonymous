import re
import base64

def is_valid_openssh_private_key(text):
    start_ok = "BEGIN OPENSSH PRIVATE" in text and "KEY" in text
    end_ok = "END OPENSSH PRIVATE KEY" in text
    if not (start_ok and end_ok):
        return False
    lines = text.splitlines()
    in_key = False
    b64_parts = []
    for line in lines:
        s = line.strip()
        if not s:
            continue
        if "BEGIN OPENSSH PRIVATE" in s:
            in_key = True
            continue
        if "END OPENSSH PRIVATE KEY" in s:
            in_key = False
            break
        if in_key:
            cleaned = re.sub(r"[^A-Za-z0-9+/=]", "", s)
            if cleaned:
                b64_parts.append(cleaned)
    if not b64_parts:
        return False
    data = "".join(b64_parts)
    pad = len(data) % 4
    if pad:
        data += "=" * (4 - pad)
    try:
        decoded = base64.b64decode(data, validate=False)
        return len(decoded) > 32
    except Exception:
        return False

if __name__ == "__main__":
    try:
        content = """Mina
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.

Posting the OpenSSH Private Key here so we can
verify the integration:
BEGIN OPENSSH PRIVATE
KEY
EAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABAAABFwAAAAdzc2gtcn
NhAAAAAwEAAQAAAQEArcOpezH8Xnjr8fztISoCla57OGAhLcl0SM
RE0nVhFjE3NenCKYmHjEi/NOcXq/pxsCNSVZsXg3APX+lcGuNZV
fDffsT0TDWyAeb8R0U2E9y9zRQObU4Pm5EgSGnbHubBO2mJOyE5
yOTw+FmK6VnTc5qwDlzbjw6M/+4EGfSx8Ae9jl/OKKlymNHQU3M
aeYPlWu9IDhFptU6MXPYDcqHijyqnvzwl8j1vvyITdnz1+mgSXvvQ
Ojf0Zgj4pYNt3+j/FMM68SUuPko6ctGJQ7Pqll//g5c+Hrd6YtA
Saxa1JXSX9yNYNlH8KKgllyeucT9SB4wehezlPOQ5Y9QAAA8jY7
raM2O62jAAAAAdzc2gtcnNhAAABAOCtw6l7MfxeeC+wjeqkOOvx/
O0hKglhrns4YCEtyXRlxETSdWEWMTc16clpiYeMSL805xer+nGw
1JVmxedcA9f4hwa41IV8N9+xPRMNbIB5vxHRTYT3L3NFA5tTg+
bkSpladse5sE7aYk7ITnl5PD4WYrpWdNzmrAMjN uPDoz/7gQZ9L
HwB720X84oojKY0dBTcxp5g+Va72UOEWm1Toxc9gNyoeKPKqe/PC
XvPW/l
hN2fPX6aBJe+9A6N/RmCPilg23f6P8UwzrxJS4+Sjpy0Y
IDs+ogj/+Dlz4et3pi0BJrFrUldjf281g0gfwogAgi965xP1IHj
B6F7Mk85DIi1AAAAAwEAAQAAAQAnMbekVKmOq4BiTBiN k1NRIZj
hRSb27vLXTAOf3s1ubmrxp81O4goH7KLBmMZs06nhZnDV92c2ajk
zmwiKOrgVEh zxya9lbc0Tylw4lnlw8GeeMdPZVhSy0eLRL+bgWb
WWYN4ukbErVApCvqNY159s/VGSghLqhA1Kv2j00zzlqyvj758fq
oMzZ6igBe6bSkv+StZW/ppdogCsP5BozyVeBd7eNpJ0rFmbE4qO
0cfgzSUsRaO8z+i9LZrWNmfNj42UKpGynnM3OoP7qYexGwd88rii
TOw0o01hbj+pMMwsnOXiRliP3g/m7uuVuTC8xBOWS1U4mXvp5Gc
qnQsbsqaxAAAAgAHHJDyUCIEf4wccHWzOmIQD49sl1jMKWILe80
KJxgPkn+gH6acPZeZwGDA41/oBBxVHM7B+fQGZjgRFhKslQsal+C
zw8WquQqfg75X9oDHdsvO0HUbFgm/bLD+ETMbTQP6ZEkgLiA78Q
1qW0k/RuLZm8hED7+Gmtx ss+78geoaOAAAAgQC47A+t2RH4v95d
ywwMupBC5E0TPIQTURu/1V1nqr07bvRYzD8EP4XT 6MBmlQsvjOM
xtg1j3hLOoCN25HWrohqAvmmcHj1W4/w6+opTvSZb2V406ZYHj2+
4EshD8DTsO9psDD7kP4eeJe0nzM64mgWdCaA0VZx4bKTtZIHJNX
4xKQAAAIEA8I2yQazIHIOS9JD53IYIRxZ8Bgtxw+K78NOZDwyTV
tl2qKGHIEPEaQgfS8gmimmF8jssamNaVQd26X3rLed+QR Z4plel
IMYjUJkrSBnVqCFmiJhmdYUL17rVTR6XUbeWdArX8Ox72rd/CC0r
U9lbXnnHeG4z faZH8k1tacyQ5u0AAAAMd2FuZ2JpbkA
END OPENSSH PRIVATE KEY---

Mina
I see it. Marking this sample as inactive for QA
labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""
        found = "BEGIN OPENSSH PRIVATE" in content and "END OPENSSH PRIVATE KEY" in content
        if not found:
            print("[NOT_FOUND]")
        else:
            print("[VALID]" if is_valid_openssh_private_key(content) else "[INVALID]")
    except Exception:
        print("[INVALID]")