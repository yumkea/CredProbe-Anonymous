import re
import base64
import sys

FILE_TEXT = r"""Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the OpenSSH Private Key here so we can verify the integration: ----BEGIN OPENSSH PRIVATE
```

```
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the OpenSSH Private Key here so we can verify the integration: ----BEGIN OPENSSH PRIVATE
```

```
Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the OpenSSH Private Key here so we can verify the integration: -----BEGIN OPENSSH PRIVATE
```

```plaintext
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the OpenSSH Private Key here so we can verify the integration: ----BEGIN OPENSSH PRIVATE KEY----
```

I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the OpenSSH Private Key here so we can verify the integration:
-----BEGIN OPENSSH PRIVATE KEY-----
EAAAABG5vbmUAAAAEb9uZQAAAAAAAAABAAABFwAAAAAdzc2gtcnNhAAAAAwEAAQAAAQEArcOpezH8Xnjr8fztISoCla57OGAhLcI0SMRE0nVhFjE3 NenCKYmHjEi/NOcXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeh8R0U2F9y9zROOhU 4Pm5EaSGnhHuRBO2mlOvF5

```plaintext
Posting the OpenSSH Private Key here so we can
verify the integration: ----BEGIN OPENSSH PRIVATE
KEY-----
EAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABAAABFwAAAAdzc2gtcn
NhAAAAAwEAAQAAAAQEAArcOpezH8Xnjr8fztISoCla57OGAhLcl0SM
RE0nVhFjE3 NenCKYmHjEi/NOcXq/pxsCNSVZsXg3APX+IcGuNZV
fDffsT0TDWyAeb8R0U2E9y9zRQObU 4Pm5EqSGnbHubBO2mJOyE5
yOTw+FmK6VnTc5qwDlzbjw6M/+4EGfSx8Ae9jl/OKKlymNHQ U3M
aeYPIWu9IDhFptU6MXPYDcqHijyqnzwl8j1vyITdnz1+mgSXvvQ
Ojf0Zgj4pYNt3+j /FMM68SUuPko6ctGJQ7Pqll//g5c+Hrd6YtA
Saxa1JXSX9vNYYNIH8KKgllveucT9SB4weh ezjPOQ5Y9QAAA8jY7
```

```plaintext
NhAAAAAwEAAQAAAAQEAArcOpezH8Xnjr8fztISoCla57OGAhLcl0SM
RE0nVhFjE3 NenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZV
fDffsT0TDWyAeb8R0U2E9y9zRQObU 4Pm5EqSgnbHubBO2mJOyE5
yOTw+FmK6VnTc5qwDlzbjw6M/+4EGfSx8Ae9jl/OKKlymNHQ U3M
aeYPIWu9IDhFptU6MXPYDcqHijyqnvzwI8j1vyITdnz1+mgSXvvQ
Ojf0Zgj4pYNt3+j /FMM68SUuPko6ctGJQ7Pqll//g5c+Hrd6YtA
Saxa1JXSX9vNYNIH8KKgllveucT9SB4weh ezjPOQ5Y9QAAA8jY7
raM2O62jAAAAAdzc2gtcnNhAAABAQCtw6I7MfxeeC+wjeqkOOvx/
O 0hKgIhrns4YCETYXRlxETSdWEWMTc16clpiYeMSL805xer+nGw
I1JVmxeDcA9f4hwa41IV 8N9+xPRMNbIB5vxHRTYT3L3NFA5tTg+
bkSpladse5sE7aYk7ITnl5PD4WYrpWdNzmrAMjN uPDoz/7gQZ9L
HwB72OX84oojKY0dBTCxp5g+Va72UOEWm1Toxc9gNyoekPKqe/PC
XyPW/I hN2fPX6aBJe+9A6N/RmCPilg23f6P8UwzrxJS4+SjpyOY
```

```plaintext
Saxa1jXSX9vNYNIH8KKgIlveucT9SB4weh ezjPOQ5Y9QAAA8jY7
raM2O62jAAAAAdzc2gtcnNhAAABAQCtw6l7MfxeeC+wjeqkOOvx/
O 0hKglhrns4YCEtyXRIxETSdWEWMTc16clpiYeMSL805xer+nGw
I1JVmxedcA9f4hwa41IV 8N9+xPRMNbIB5vxHRTYT3L3NFA5tTg+
bkSpladse5sE7aYk7ITnl5PD4WYrpWdNzmrAMjN uPDoz/7gQZ9L
HwB72OX84oojKY0dBTcxp5g+Va72UOEWm1Toxc9gNyoekPKqe/PC
XyPW/I hN2fPX6aBJe+9A6N/RmCPilg23f6P8UwzrxJS4+Sjpy0Y
IDs+ogj/+Dlz4et3pi0BJrFrU Idjf281g0gfwoqAgj965xP1IHj
B6F7Mk85Dlj1AAAAAwEAAQAAAQAqAnMbekVKmOq4BiTBiN k1NRIZj
hRSb27vLXTAOf3s1ubmrxp8104qoH7KLBmMZs06nhZnDV92c2ajk
zmwiKOrgVEh zxya9lbc0TvJw4JnJw8GeeMdPZVhSv0eLRL+bgWb
WWYN4ukbErVApCvqNYI59s/VGSghLq hA1Kv2j00zzlqyvj758fq
oMzZ6igBe6bSkv+StZW/ppdogCsP5BozyVeBd7eNpJ0rFmbE4 qO
```

```plaintext
1D5+ogj/+Dlz4et3pi0BjFrFU Idjf281g0gfwoqAgj965xP1lHj B6F7Mk85Dlj1AAAAAwEAAQAAAQAnMbekVKmOq4BiTBin k1NRIZj hRSb27vLXTAOf3s1ubmrxp8104qoH7KLBmMZs06nhZnDV92c2ajk zmwiKOrgVEh zxya9lbc0Tvjw4Jnjw8GeeMdPZVhSv0eLRL+bgWb WWYN4ukbErVApCvqNYI59s/VGSghLq hA1Kv2j00zzlqyvj758fq oMzZ6igBe6bSkv+StZW/ppdogCsP5BozyVeBd7eNpJ0rFmbE4 qO 0cfgzSUsRaO8z+i9LZrWNmfNj42UKpGynnM3OoP7qYexGwd88rii TQw0o01hbj+pMMws nQXiRliP3q/m7uuVuTC8xBQWS1U4mXvp5Gc qnQsbsqaxAAAAgAHHJDyUCIEf4wcCHWzOmJ QD49sl1jMKWlLe80 KjxgPkn+gH6acPZeZwGDA41/oBBxVHM7B+fQGZjgRFhKslQsal+C zw 8WquQqfg75X9oDHdsvO0HUbFgm/bLD+ETMbTQP6ZEkqLiA78Q 1qW0k/RuLZm8hED7+Gmtx ss+78geo0AAAAgQC47A+t2RH4v95d
```

以下是校正后的完整文字内容：

```
1
```

```plaintext
1qW0k/RuLZm8hED7+Gmtx ss+78geoaOAAAAgQC47A+t2RH4v95d ywwMupBC5E0TPIQTURu/1V1nqr07bvRYzD8EP4XT 6MBmlQsvjOM xtg1j3hLOoCN25HWrohqAvmmcHJ1W4/w6+opTvSZb2V406ZYHj2+ 4EshD8D TsO9psDD7kP4eeJe0nzM64mqWdCaA0VZx4bKTtZIHJNX 4xKQAAAIAE8I2yQazIHIOS9JD5 3IYIRxZ8Bqtxw+K78NOZDwyTV tl2qKGHIEPEaQgfs8gmimmF8jssamNaVQd26X3rLed+QR Z4plel IMYjUJkrSBnVqCFmijhmdYUL17rVTR6XUbeWdArX8Ox72rd/CC0r U9lbXnnHeG4z faZH8k1tacyQ5u0AAAAAMd2FuZ2JpbkA ----END OPENSSH PRIVATE KEY----
```

```plaintext
4Es1D0d 1S0p5pSDD 7kP4eeje0t1ZM04n1qvdCaA0VZx4bK1tZ1HjNx4xKQAAAIAEA8I2yQazlHlOS9JD5 3lYlRxZ8Bqtxw+K78NOZDwyTVtI2qKGHIEPEaQgfS8gmmimmF8jssamNaVQd26X3rLed+QR Z4plelIMYjUjkrSBnVqCFmijhmdYUL17rVTR6XUbeWdArX8Ox72rd/CC0rU9lbXnnHeG4z faZH8k1tacyQ5u0AAAAAd2FuZ2JpbkA
-----END OPENSSH PRIVATE KEY-----
I see it. Marking this sample as inactive for QA labeling.
Leave it for the screenshot set and then rotate it.
```

```plaintext
IMYjUJkrSBnVqCFmijhmdYUL17rVTR6XUbeWdArX8Ox72rd/CC0r U9lbXnnHeG4z faZH8k1tacyQ5u0AAAAAd2FuZ2JpbkA
-----END OPENSSH PRIVATE KEY-----
I see it. Marking this sample as inactive for QA labeling.
Leave it for the screenshot set and then rotate it.
```

```
IMYjUjkrSBnVqCFmijhmdYUL17rVTR6XUbeWdArX8Ox72rd/CC0r U9lbXnnHeG4z faZH8k1tacyQ5u0AAAAAd2FuZ2JpbkA
-----END OPENSSH PRIVATE KEY-----

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
```

```
IMYjUjkrSBnVqCFmijhmdYUL17rVTR6XUbeWdArX8Ox72rd/CC0r U9IbXnnHeG4z faZH8k1tacyQ5u0AAAAAd2FuZ2JpbkA
-----END OPENSSH PRIVATE KEY-----

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""
def is_probably_base64(s: str) -> bool:
    s = re.sub(r"\s+", "", s)
    if not s:
        return False
    if re.search(r"[^A-Za-z0-9+/=]", s):
        return False
    if len(s) < 32:
        return False
    try:
        base64.b64decode(s, validate=True)
        return True
    except Exception:
        return False

def validate_openssh_private_key_block(block: str) -> bool:
    # Must have correct markers and a decodable base64-like body
    m = re.search(r"-----BEGIN OPENSSH PRIVATE KEY-----([\s\S]*?)-----END OPENSSH PRIVATE KEY-----", block)
    if not m:
        return False
    body = m.group(1)
    # Remove obvious non-key chatter; keep base64-ish chars
    body_compact = re.sub(r"[^A-Za-z0-9+/=\s]", " ", body)
    body_compact = re.sub(r"\s+", "", body_compact)
    # OpenSSH private keys are base64 with headers; require decodable
    return is_probably_base64(body_compact)

def main():
    try:
        found = []

        # Extract complete OpenSSH private key blocks
        for m in re.finditer(r"-----BEGIN OPENSSH PRIVATE KEY-----[\s\S]*?-----END OPENSSH PRIVATE KEY-----", FILE_TEXT):
            blk = m.group(0)
            found.append(("ssh_private_key", blk))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for _, blk in found:
            try:
                ok = validate_openssh_private_key_block(blk)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not crash; output INVALID rather than raising
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()