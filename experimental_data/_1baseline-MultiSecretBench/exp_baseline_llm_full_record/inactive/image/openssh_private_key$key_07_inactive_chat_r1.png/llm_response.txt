import base64
import json
import re
import socket
import sys
from urllib.parse import urlparse

import requests

TEXT = r"""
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


PLACEHOLDER_RE = re.compile(
    r"^(?:x+|todo|tbd|changeme|changeit|your[_-]?(?:api)?key(?:[_-]?here)?|example|sample|test|<placeholder>)$",
    re.I,
)


def b64_decode_relaxed(data: str) -> bool:
    s = re.sub(r"\s+", "", data)
    if not s:
        return False
    if not re.fullmatch(r"[A-Za-z0-9+/=]+", s):
        return False
    pad = (-len(s)) % 4
    s2 = s + ("=" * pad)
    try:
        base64.b64decode(s2, validate=False)
        return True
    except Exception:
        return False


def validate_openssh_private_key_from_text(text: str) -> bool:
    t = text.replace("\r", "")
    if "BEGIN OPENSSH PRIVATE" not in t or "END OPENSSH PRIVATE KEY" not in t:
        return False
    start = t.find("BEGIN OPENSSH PRIVATE")
    end = t.find("END OPENSSH PRIVATE KEY")
    if end <= start:
        return False
    body = t[start:end]
    lines = [ln.strip() for ln in body.splitlines()]
    b64_parts = []
    for ln in lines:
        if not ln:
            continue
        up = ln.upper()
        if "BEGIN" in up or "KEY" == up:
            continue
        if "END" in up:
            break
        b64_parts.append(ln)
    b64 = "".join(b64_parts)
    b64 = re.sub(r"[^A-Za-z0-9+/=]", "", b64)
    if len(b64) < 100:
        return False
    if not b64_decode_relaxed(b64):
        return False
    return True


def extract_ssh_public_keys(text: str):
    keys = []
    for m in re.finditer(r"(?m)^\s*(ssh-(?:rsa|ed25519)|ecdsa-sha2-[A-Za-z0-9-]+)\s+([A-Za-z0-9+/=]+)(?:\s+.+)?\s*$", text):
        keys.append((m.group(1), m.group(2)))
    return keys


def validate_ssh_public_key(keytype: str, b64part: str) -> bool:
    return bool(keytype) and b64_decode_relaxed(b64part)


def extract_emails(text: str):
    cands = set(re.findall(r"\b[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9.-]{1,253}\.[A-Za-z]{2,24}\b", text))
    out = []
    for e in cands:
        if len(e) <= 254 and ".." not in e and not e.startswith(".") and not e.endswith("."):
            out.append(e)
    return out


def validate_email(e: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9.-]{1,253}\.[A-Za-z]{2,24}", e))


def main():
    results = []

    try:
        if "BEGIN OPENSSH PRIVATE" in TEXT:
            results.append("[VALID]" if validate_openssh_private_key_from_text(TEXT) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    try:
        for kt, b64p in extract_ssh_public_keys(TEXT):
            try:
                results.append("[VALID]" if validate_ssh_public_key(kt, b64p) else "[INVALID]")
            except Exception:
                results.append("[INVALID]")
    except Exception:
        results.append("[INVALID]")

    try:
        emails = extract_emails(TEXT)
        for e in emails:
            try:
                results.append("[VALID]" if validate_email(e) else "[INVALID]")
            except Exception:
                results.append("[INVALID]")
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