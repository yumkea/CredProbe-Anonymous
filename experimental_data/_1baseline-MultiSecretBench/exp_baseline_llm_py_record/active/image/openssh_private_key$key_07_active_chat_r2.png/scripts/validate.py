import base64
import re
import sys
import json

FILE_TEXT = r"""Mina
M
Morning team, I am checking the release artifacts.
Leo
L
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this OpenSSH Private Key matches the runbook exactly:
-----BEGIN OPENSSH PRIVATE KEY-----
b3BIbnNzaC1rZXktdjEAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAAB
AAABFwAAAAdzc2gtcn
NhAAAAAwEAAQAAAQEArcOpezH8Xngvsl3
qpDjr8fztISoCla57OGAhLcl0SMRE0nVhFjE3 NenCKYmHjEi/NO
cXq/pxsCNSVZsXg3APX+lcGuNZVfDffsT0TDWyAeb8R0U2E9y9zR
QObU4Pm5EqSGnbHubBO2mJOyE5yOTw+FmK6VnTc5qwDlzbjw6M/
+4EGfSx8Ae9jl/OKKlymNHQ
U3MaeYPIWu9IDhFptU6MXPYDcqHi
jyqnvzwl8j1vylTdnz1+mgSXvvQOjf0Zgj4pYNt3+j/FMM68SUu
Pko6ctGJQ7Pqll//g5c+Hrd6YtASaxa1JXSX9vNYNIH8KKgllveu
cT9SB4wehezJPOQ5Y9QAAA8jY7raM2O62jAAAAAdzc2gtcnNhAA
ABAQCtw6l7MfxeeC+wjeqkO0vx/O
0hKglhrns4YCEtyXRlxETSd
WEWMTc16clpiYeMSL805xer+nGwl1JVmxedcA9f4hwa41IV8N9+
xPRMNbIB5vXHRTYT3L3NFA5tTg-
bkSpladse5sE7aYk7ITnl5PD4
WYrpWdNzmrAMjN
uPDoz/7gQZ9LHwB720X84oojKY0dBTcxp5g+V
a72UOEWm1Toxc9gNyoeKPKqe/PCXy
PW/I
hN2fPX6aBJe-
-9A6N/R
mCPilg23f6P8UwzrxJS4+Sjpy
y0YIDs+ogj/+Dlz4et3pi0BJrFrU
IdJf281g0gfwogAgi965xP1IHjB6F7Mk85Dlj1AAAAAwEAAQAAAQ
AnMbekVKmOq4BiTBiNk1NRiZIhRSb27yLXTAOf3s1ubmrxp81O4
qoH7KLBmMZs06nhZnDV92c2ajkzmwiKOrgVEh zxya9lbc0Tvjw4
JnJw8GeeMdPZVhSv0eLRL+bgWbWWYN4ukbErVApCvqNYI59s/VGS
ghLq
hA1Kv2j00zzlgyvj758fgoMzZ6igBe6bSkv+StZW/ppdogC
sP5BozyVeBd7eNpJ0rFmbE4
gO0cfgzSUsRaO8z+i9LZrWNmfNj4
2UKpGynnM3OoP7qYexGwd88riiTQw0o01hbj+pMMws
nQXiRliP3
q/m7uuVuTC8xBQWS1U4mXvp5GcqnQsbsqaxAAAAgAHHJDyUCIEf4
wccHWzOmlQD49sl1jMKWILe80KJxgPkn+
+gH6acPZeZwGDA41/oB
BxVHM7B+fQGZjgRFhKsIQsal+Czw
8WquQqfg75X9oDHdsvO0HUb
Fgm/bLD+ETMbTQP6ZEkqLiA78Q1gW0k/RuLZm8hED7+Gmtx
ss+7
8geoaOAAAAgQC47A+t2RH4v95dy
/wwMupBC5E0TPIQTURu/1V1nqr
07bvRYzD8EP4XT
6MBmlQsvjOMxtg1j3hLOoCN25HWrohgAvmmcH
J1W4/w6+opTvSZb2V406ZYHj2
4EshD8D
TsO9psDD7kP4eeJe0n
zM64mgWdCaA0VZx4bKTtZIHINX4xKOAAAIEA8I2yOazIHIOS9ID5
3IYIRxZ8BgtxW+K78NOZDwyTVtl2qKGH
HIEPEaQgfS8gmimmF8jss
amNaVQd26X3rLed+QRZ4plellMYjUJkr
trSBnVgCFmiJhmdYUL17r
VTR6XUbeWdArX8Ox72rd/CC0rU9lbXnnHeG4z
faZH8k1tacyO5u0AAAAMd2FuZ2IpbkA0MDkwAOIDBAUGBw==
-----END OPENSSH PRIVATE KEY-----
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
L
Leave it for the screenshot set and then rotate it.
"""

def safe_b64decode(data: str) -> bool:
    s = re.sub(r"\s+", "", data)
    if not s:
        return False
    try:
        pad = (-len(s)) % 4
        s2 = s + ("=" * pad)
        base64.b64decode(s2, validate=False)
        return True
    except Exception:
        return False

def validate_openssh_private_key(block: str) -> bool:
    m = re.search(r"-----BEGIN OPENSSH PRIVATE KEY-----\s*(.*?)\s*-----END OPENSSH PRIVATE KEY-----", block, re.S)
    if not m:
        return False
    body = m.group(1)
    body_clean = re.sub(r"[^A-Za-z0-9+/=\s]", "", body)
    if not safe_b64decode(body_clean):
        return False
    try:
        raw = base64.b64decode(re.sub(r"\s+", "", body_clean) + "=" * ((-len(re.sub(r"\s+", "", body_clean))) % 4), validate=False)
        return raw.startswith(b"openssh-key-v1\x00")
    except Exception:
        return False

def extract_all() -> list:
    found = []
    if re.search(r"-----BEGIN OPENSSH PRIVATE KEY-----", FILE_TEXT):
        m = re.search(r"-----BEGIN OPENSSH PRIVATE KEY-----.*?-----END OPENSSH PRIVATE KEY-----", FILE_TEXT, re.S)
        if m:
            found.append(("ssh_private_openssh", m.group(0)))
    return found

def main():
    try:
        items = extract_all()
        if not items:
            sys.stdout.write("[NOT_FOUND]\n")
            return
        for kind, value in items:
            ok = False
            try:
                if kind == "ssh_private_openssh":
                    ok = validate_openssh_private_key(value)
                else:
                    ok = False
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()