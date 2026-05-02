import re, base64, sys

def try_b64decode(data: str) -> bool:
    try:
        s = re.sub(r"\s+", "", data)
        pad = (-len(s)) % 4
        s += "=" * pad
        base64.b64decode(s.encode("ascii"), validate=False)
        return True
    except Exception:
        return False

def validate_openssh_private_key(text: str) -> bool:
    # Accept common mangling in chats/screenshots: "BEGIN OPENSSH PRIVATE\nKEY" and missing dashes
    t = text.replace("\r\n", "\n")
    t = re.sub(r"BEGIN\s+OPENSSH\s+PRIVATE\s*\n\s*KEY", "BEGIN OPENSSH PRIVATE KEY", t, flags=re.IGNORECASE)
    t = re.sub(r"END\s+OPENSSH\s+PRIVATE\s+KEY", "END OPENSSH PRIVATE KEY", t, flags=re.IGNORECASE)

    # Extract between BEGIN/END markers (with or without dashes around them)
    m = re.search(
        r"(?:-*\s*)BEGIN OPENSSH PRIVATE KEY(?:\s*-*)\s*(.*?)\s*(?:-*\s*)END OPENSSH PRIVATE KEY(?:\s*-*)",
        t,
        flags=re.IGNORECASE | re.DOTALL,
    )
    if not m:
        return False

    body = m.group(1)
    body = re.sub(r"[^A-Za-z0-9+/=\s]", " ", body)
    body_compact = re.sub(r"\s+", "", body)

    if len(body_compact) < 200:
        return False
    if not try_b64decode(body_compact):
        return False

    # OpenSSH private key base64 decodes to binary starting with: b"openssh-key-v1\0"
    try:
        pad = (-len(body_compact)) % 4
        raw = base64.b64decode((body_compact + "=" * pad).encode("ascii"), validate=False)
        if raw.startswith(b"openssh-key-v1\x00"):
            return True
    except Exception:
        pass

    # If it decodes but header isn't present (corruption), treat as invalid
    return False

def main():
    text = """Mina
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
    try:
        found_any = False
        results = []

        # Detect OpenSSH private key (chat-mangled forms included)
        if re.search(r"BEGIN\s+OPENSSH\s+PRIVATE", text, flags=re.IGNORECASE) and re.search(r"END\s+OPENSSH\s+PRIVATE\s+KEY", text, flags=re.IGNORECASE):
            found_any = True
            try:
                results.append("[VALID]" if validate_openssh_private_key(text) else "[INVALID]")
            except Exception:
                results.append("[INVALID]")

        if not found_any:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for r in results:
            sys.stdout.write(r + "\n")
    except Exception:
        # Must not crash; output invalid for safety
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()