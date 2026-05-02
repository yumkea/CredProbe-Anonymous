import base64
import re
import sys

TEXT = r"""Mina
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

def extract_openssh_private_key_blocks(text: str):
    if "BEGIN OPENSSH PRIVATE" not in text:
        return []
    compact = re.sub(r"[ \t\r]+", "", text)
    begin = "BEGINOPENSSHPRIVATEKEY-"
    end = "ENDOPENSSHPRIVATEKEY--"
    blocks = []
    start = 0
    while True:
        i = compact.find(begin, start)
        if i == -1:
            break
        j = compact.find(end, i)
        if j == -1:
            blocks.append(compact[i:])
            break
        blocks.append(compact[i:j + len(end)])
        start = j + len(end)
    return blocks

def validate_openssh_private_key_block(block: str) -> bool:
    begin = "BEGINOPENSSHPRIVATEKEY-"
    end = "ENDOPENSSHPRIVATEKEY--"
    if not (block.startswith(begin) and block.endswith(end)):
        return False
    body = block[len(begin):-len(end)]
    if not body:
        return False
    body = re.sub(r"[^A-Za-z0-9+/=]", "", body)
    if len(body) < 80:
        return False
    try:
        decoded = base64.b64decode(body, validate=False)
        if not decoded or len(decoded) < 32:
            return False
        if b"openssh-key-v1" not in decoded[:64]:
            return False
        return True
    except Exception:
        return False

def main():
    try:
        findings = []

        for blk in extract_openssh_private_key_blocks(TEXT):
            findings.append(("ssh_private_key_openssh", blk))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in findings:
            try:
                if kind == "ssh_private_key_openssh":
                    ok = validate_openssh_private_key_block(val)
                    sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
                else:
                    sys.stdout.write("[INVALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()