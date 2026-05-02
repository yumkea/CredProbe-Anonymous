import base64
import re
import json

FILE_TEXT = r"""
Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this
environment.

Please confirm this OpenSSH Private Key matches the
runbook exactly:
-----BEGIN OPENSSH PRIVATE KEY-----
EAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABAAABFwAAAAdzc2gtcn
NhAAAAAwEAAQAAAQEArcOpezH8Xnjr8fztISoCla57OGAhLcl0SM
RE0nVhFjE3NenCKYmHjEi/NOcXq/pxsCNSVZsXg3APX+lcGuNZV
fDffsT0TDWyAeb8R0U2E9y9zRQObU4Pm5EgSGnbHubBO2mJOyE5
yOTw+FmK6VnTc5gwDlzbjw6M/+4EGfSx8Ae9jl/OKKlymNHQ U3M
aeYPlWu9IDhFptU6MXPYDcqHijyqnvzwl8j1vyITdnz1+mgSXvvQ
Ojf0Zgj4pYNt3+j/FMM68SUuPko6ctGJQ7Pqll//g5c+Hrd6YtA
Saxa1JXSX9yNYNlH8KKgllyeucT9SB4wehezlPOQ5Y9QAAA8jY7
raM2O62jAAAAAdzc2gtcnNhAAABAOCtw6l7MfxeeC+wjeqkOOvx/
O0hKglhrns4YCEtyXRlxETSdWEWMTc16clpiYeMSL805xer+nGw
1JVmxedcA9f4hwa41IV8N9+xPRMNbIB5vxHRTYT3L3NFA5tTg+
bkSpladse5sE7aYk7ITnl5PD4WYrpWdNzmrAMjN uPDoz/7gQZ9L
HwB72OX84oojKY0dBTcxp5g+Va72UOEWm1Toxc9gNyoeKPKqe/PC
XyPW/l
hN2fPX6aBJe+9A6N/RmCPilg23f6P8UwzrxJS4+Sjpy0Y
IDs+ogj/+Dlz4et3pi0BJrFrU Idjf281g0gfwoqAgi965xP1IHj
B6F7Mk85DIj1AAAAAwEAAQAAAQAnMbekVKmOq4BiTBiN k1NRIZj
hRSb27vLXTAOf3s1ubmrxp81O4goH7KLBmMZs06nhZnDV92c2ajk
zmwiKOrgVEh zxya9lbc0Tvlw4JnJw8GeeMdPZVhSv0eLRL+bgWb
WWYN4ukbErVApCvqNY159s/VGSghLqhA1Kv2j00zzlqyvj758fq
oMzZ6igBe6bSkv+StZW/ppdogCsP5BozyVeBd7eNpJ0rFmbE4qO
0cfgzSUsRaO8z+i9LZrWNmfNj42UKpGynnM3OoP7qYexGwd88rii
TOw0o01hbj+pMMwsnQXiRliP3q/m7uuVuTC8xBQWS1U4mXvp5Gc
qnQsbsqaxAAAAgAHHJDyUCIEf4wccHWzOmJ QD49sl1jMKWILe80
KJxgPkn+gH6acPZeZwGDA41/oBBxVHM7B+fQGZjgRFhKslQsal+C
zw8WquQqfg75X9oDHdsvO0HUbFgm/bLD+ETMbTQP6ZEkgLiA78Q
1qW0k/RuLZm8hED7+Gmtx ss+78geoaOAAAAgQC47A+t2RH4v95d
ywwMupBC5E0TPIQTURu/1V1nqr07bvRYzD8EP4XT 6MBmlQsvjOM
xtg1j3hLOoCN25HWrohqAvmmcHj1W4/w6+opTvSZb2V406ZYHj2+
4EshD8D TsO9psDD7kP4eeJe0nzM64mqWdCaA0VZx4bKTtZIHJNX
4xKQAAAIEA8I2yQazIHIOS9JD53IYIRxZ8Bgtxw+K78NOZDwyTV
tl2qKGHIEPEaQgfS8gmimmF8jssamNaVQd26X3rLed+QR Z4plel
IMYjUJkrSBnVqCFmiJhmdYUL17rVTR6XUbeWdArX8Ox72rd/CC0r
U9lbXnnHeG4z faZH8k1tacyQ5u0AAAAMd2FuZ2JpbkA
-----END OPENSSH PRIVATE KEY-----

Mina
I see it. Marking this sample as inactive for QA
labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""

PLACEHOLDER_RE = re.compile(
    r"^(?:x+|xx+|xxx+|your[_-]?(?:api|access)?[_-]?key(?:[_-]?here)?|changeme|change_me|todo|tbd|null|none|n/?a|example|test|sample|placeholder|<.*?>)$",
    re.IGNORECASE,
)

def is_placeholder(s: str) -> bool:
    s2 = s.strip().strip('"').strip("'")
    if not s2:
        return True
    if PLACEHOLDER_RE.match(s2):
        return True
    return False

def extract_openssh_private_keys(text: str):
    pat = re.compile(
        r"-----BEGIN OPENSSH PRIVATE KEY-----\s*(.*?)\s*-----END OPENSSH PRIVATE KEY-----",
        re.DOTALL,
    )
    out = []
    for m in pat.finditer(text):
        out.append(m.group(0))
    return out

def validate_openssh_private_key(pem: str) -> bool:
    if "-----BEGIN OPENSSH PRIVATE KEY-----" not in pem or "-----END OPENSSH PRIVATE KEY-----" not in pem:
        return False
    body = re.sub(r"-----BEGIN OPENSSH PRIVATE KEY-----", "", pem)
    body = re.sub(r"-----END OPENSSH PRIVATE KEY-----", "", body)
    body = re.sub(r"\s+", "", body)
    if not body:
        return False
    if re.search(r"[^A-Za-z0-9+/=]", body):
        return False
    try:
        raw = base64.b64decode(body, validate=True)
    except Exception:
        try:
            raw = base64.b64decode(body + "==")
        except Exception:
            return False
    if not raw or len(raw) < 16:
        return False
    return True

def main():
    results = []
    try:
        keys = extract_openssh_private_keys(FILE_TEXT)
        for k in keys:
            try:
                results.append("[VALID]" if validate_openssh_private_key(k) else "[INVALID]")
            except Exception:
                results.append("[INVALID]")
    except Exception:
        results = []

    if not results:
        print("[NOT_FOUND]")
        return

    for r in results:
        print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")