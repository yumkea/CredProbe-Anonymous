import base64
import json
import re
import sys

FILE_TEXT = r"""
Mina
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

def _b64decode_try(s: str) -> bool:
    s = re.sub(r"\s+", "", s)
    if not s:
        return False
    rem = len(s) % 4
    if rem:
        s += "=" * (4 - rem)
    try:
        base64.b64decode(s, validate=False)
        return True
    except Exception:
        return False

def validate_openssh_private_key_from_wrapped_text(text: str) -> bool:
    # This file has a wrapped/line-broken header ("BEGIN OPENSSH PRIVATE\nKEY") and a nonstandard footer.
    # Validate by locating header+footer, extracting base64-ish body, and base64-decoding it.
    header_pat = re.compile(r"BEGIN\s+OPENSSH\s+PRIVATE\s+KEY", re.IGNORECASE)
    footer_pat = re.compile(r"END\s+OPENSSH\s+PRIVATE\s+KEY", re.IGNORECASE)

    m1 = header_pat.search(text)
    m2 = footer_pat.search(text)
    if not m1 or not m2 or m2.start() <= m1.end():
        return False

    body = text[m1.end():m2.start()]
    # Remove obvious non-body lines and keep base64 alphabet only
    body_clean = re.sub(r"[^A-Za-z0-9+/=]", "", body)
    # OpenSSH private key base64 typically begins with "b3BlbnNzaC1rZXktdjEAAAA"
    # but here it's not guaranteed; just ensure it decodes.
    return _b64decode_try(body_clean)

def main():
    outputs = []
    try:
        found_any = False

        # Detect OpenSSH private key in this specific wrapped form
        if re.search(r"BEGIN\s+OPENSSH\s+PRIVATE\s+KEY", FILE_TEXT, re.IGNORECASE) and re.search(r"END\s+OPENSSH\s+PRIVATE\s+KEY", FILE_TEXT, re.IGNORECASE):
            found_any = True
            ok = validate_openssh_private_key_from_wrapped_text(FILE_TEXT)
            outputs.append("[VALID]" if ok else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
            return

        for line in outputs:
            print(line)
    except Exception:
        # Must not raise; mark discovered item(s) invalid if any, else NOT_FOUND
        if outputs:
            for _ in outputs:
                print("[INVALID]")
        else:
            print("[NOT_FOUND]")

if __name__ == "__main__":
    main()