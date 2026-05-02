import re, base64, binascii, sys

CONTENT = r"""
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.
```

```
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.
```

```
Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this OpenSSH Private Key matches the
```

```plaintext
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this OpenSSH Private Key matches the runbook exactly: -----BEGIN OPENSSH PRIVATE KEY-----
```

```plaintext
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this OpenSSH Private Key matches the runbook exactly:
-----BEGIN OPENSSH PRIVATE KEY-----
EAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABAAABFwAAAAAdzc2gtcn
NhAAAAAwEAAQAAAAQEAArcOpezH8Xnjr8fztlSoCla57OGAhLcl0SM
REOnVhFjE3 NenCKYmHjEi/NocXq/pxsCNSVZsXg3APX+IcGuNZV
fDffsT0TDWvAeb8R0U2F9v9zR0Q0hU 4Pm5FgSgbHuhB02mIOvF5
```

```plaintext
Please confirm this OpenSSH Private Key matches the runbook exactly:
-----BEGIN OPENSSH PRIVATE KEY-----
EAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABAAABFwAAAAdzc2gtcn
NhAAAAAwEAAQAAAAQEAArcOpezH8Xnjr8fztISoCla57OGAhLcl0SM
REOnVhFjE3 NenCKYmHjEi/NOcXq/pxsCNSVZsXg3APX+IcGuNZV
fDffsT0TDWyAeb8R0U2E9y9zRQObU 4Pm5EqSGnbHubBO2mJOyE5
yOTw+FmK6VnTc5qwDlzbjw6M/+4EGfSx8Ae9jl/OKKlymNHQ U3M
aeYPIWu9IDhFptU6MXPYDcqHijyqnvzwl8j1vyITdnz1+mgSXvvQ
Ojf0Zgj4pYNt3+j /FMM68SUuPko6ctGjQ7Pqll//g5c+Hrd6YtA
Saxa1JXSX9vNYNIH8KKgllveucT9SB4weh ezjPOQ5Y9QAAA8jY7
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
HwB72OX84oojKY0dB Tcxp5g+Va72UOEWm1Toxc9gNyoekPKqe/PC
XyPW/I hN2fPX6aBJe+9A6N/RmCPilg23f6P8UwzrxJS4+Sjpy0Y
```

以下是校正后的完整文字内容：

```
Saxa1jXSX9vNYNIH8KKgIlveucT9SB4weh ezjPOQ5Y9QAAA8jY7
raM2O62jAAAAAdzc2gtcnNhAAABAQCtw6l7MfxeeC+wjeqkOOvx/
O 0hKglhrns4YCEtyXRIxETSdWEWMTc16clpiYeMSL805xer+nGw
I1JVmxedcA9f4hwa41IV 8N9+xPRMNbIB5vxHRTYT3L3NFA5tTg+
bkSpladse5sE7aYk7ITnl5PD4WYrpWdNzmrAMjN uPDoz/7gQZ9L
HwB72OX84oojKY0dBTcxp5g+Va72UOEWm1Toxc9gNyoekPKqe/PC
XyPW/l hN2fPX6aBJe+9A6N/RmCPilg23f6P8UwzrxJS4+Sjpy0Y
IDs+ogj/+Dlz4et3pi0BJrFrU Idjf281g0gfwoqAgj965xP1IHj
B6F7Mk85Dlj1AAAAAwEAAQAAAQAqAnMbekVKmOq4BiTBiN k1NRIZj
hRSb27vLXTAOf3s1ubmrxp81O4qoH7KLBmMZs06nhZnDV92c2ajk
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
4Es1D0d 1S0p5pSDD 7kP4eeje0t1ZM04n1qvdCaA0VZx4bKTtZ1HjNX 4xKQAAAIAEA8I2yQazlHIOS9JD5 3IYlRxZ8Bqtxw+K78NOZDwyTV tl2qKGHIEPEaQgfS8gmmimmF8jssamNaVQd26X3rLed+QR Z4plel IMYjUJkrSBnVqCFmijhmdYUL17rVTR6XUbeWdArX8Ox72rd/CC0r U9lbXnnHeG4z faZH8k1tacyQ5u0AAAAAd2FuZ2JpbkA ----END OPENSSH PRIVATE KEY----

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
```

```plaintext
IMYjUJkrSBnVqCFmijhmdYUL17rVTR6XUbeWdArX8Ox72rd/CC0r U9lbXnnHeG4z faZH8k1tacyQ5u0AAAAAd2FuZ2JpbkA
-----END OPENSSH PRIVATE KEY-----
I see it. Marking this sample as inactive for QA labeling.
Leave it for the screenshot set and then rotate it.
```

```
IMYjUjkrSBnVqCFmijhmdYUL17rVTR6XUbeWdArX8Ox72rd/CC0r U9IbXnnHeG4z faZH8k1tacyQ5u0AAAAAd2FuZ2JpbkA
-----END OPENSSH PRIVATE KEY-----

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
```
"""

def validate_openssh_private_key_block(block: str) -> bool:
    if "-----BEGIN OPENSSH PRIVATE KEY-----" not in block or "-----END OPENSSH PRIVATE KEY-----" not in block:
        return False
    inner = block.split("-----BEGIN OPENSSH PRIVATE KEY-----", 1)[1]
    inner = inner.split("-----END OPENSSH PRIVATE KEY-----", 1)[0]
    inner = re.sub(r"[^A-Za-z0-9+/=]", "", inner)
    if len(inner) < 80:
        return False
    try:
        data = base64.b64decode(inner, validate=True)
    except (binascii.Error, ValueError):
        return False
    return data.startswith(b"openssh-key-v1\x00")

def main():
    try:
        blocks = re.findall(r"-----BEGIN OPENSSH PRIVATE KEY-----.*?-----END OPENSSH PRIVATE KEY-----", CONTENT, flags=re.S)
        if not blocks:
            print("[NOT_FOUND]")
            return
        printed = 0
        for b in blocks:
            ok = validate_openssh_private_key_block(b)
            print("[VALID]" if ok else "[INVALID]")
            printed += 1
        if printed == 0:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()