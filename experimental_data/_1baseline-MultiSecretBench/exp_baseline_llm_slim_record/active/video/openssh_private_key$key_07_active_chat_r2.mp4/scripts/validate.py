import re, base64, sys

TEXT = r"""
Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this OpenSSH Private Key matches the
```

```
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.
```

```plaintext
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

Please confirm this OpenSSH Private Key matches the runbook exactly: ----BEGIN OPENSSH PRIVATE KEY---- 
```

```plaintext
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this OpenSSH Private Key matches the runbook exactly:
-----BEGIN OPENSSH PRIVATE KEY-----
b3BlbnNzaC1rZXktdjEAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAAB
AAABFwAAAAdzc2gtcn NhAAAAAwEAAQAAAQEArcOpezH8Xngvsl3
qpDjr8fztlSoCla57OGAhLc1OSMREOnVhFjE3 NenCKYmHjEi/NO
```

```plaintext
Please confirm this OpenSSH Private Key matches the runbook exactly: ----BEGIN OPENSSH PRIVATE KEY-----
b3BlbnNzaC1rZXktdjEAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAAAB
AAABFwAAAAdzc2gtcn NhAAAAAwEAAQAAAQEArcOpezH8Xngvsl3
qpDjr8fztISoCla57OGAhLcl0SMREOnVhFjE3 NenCKYmHjEi/NO
cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWYAeb8R0U2E9y9zR
QObU 4Pm5EqSGnbHubBO2mJOyE5yOTw+FmK6VnTc5qwDlzbjw6M/
+4EGfSx8Ae9jl/OKKlymNHQ U3MaeYPIWu9IDhFptU6MXPYDcqHi
jyqnvzwl8j1vyITdnz1+mgSXvvQOjf0Zgj4pYNT3+j /FMM68SUu
Pko6ctG|Q7Pqll//q5c+Hrd6YtASaxa1|XSX9vNYNIH8KKqllveu
```

以下是校正后的完整文字内容：

```
b3B1bhNzaC1PZXxtajEAAAAABG5VbmUAAAAEBm9uZQAAAAAAAAAAAB
AAABFwAAAAdzc2gtcn NhAAAAAwEAAQAAAQEArcOpezH8XngvsI3
qpDjr8fztISoClA57OGAhLcI0SMREOnVhFjE3 NenCKYmHjEi/NO
cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zR
QObU 4Pm5EqSGnbHubBO2mJOyE5yOTw+FmK6VnTc5qwDIzbjw6M/
+4EGfSx8Ae9jI/OKKlymNHQ U3MaeYPIWu9IDhFptU6MXPYDcqHi
jyqnvzwI8j1vyITdnz1+mgSXvvQOjf0Zgj4pYNt3+j /FMM68SUu
Pko6ctGJQ7PqII//g5c+Hrd6YtASaxa1JXSX9vNYNIH8KKgIlveu
cT9SB4weh ezJPOQ5Y9QAAA8jY7raM2O62jAAAAAdzc2gtcnNhAA
ABAQCtw6l7MfxeeC+wjeqkOOvx/O 0hKglhrns4YCEtyXRlxETSd
WEWMTC16clpiYeMSL805xer+nGwl1JVmxEDcA9f4hwa41IV 8N9+
xPRMNbIB5vxHRTYT3L3NFA5tTg+bkSpladse5sE7aYk7ITnI5PD4
WYrpWdNzmrAMjN uPDoz/7gQZ9LHwB72OX84oojKY0dBTCxp5g+V
```

以下是校正后的完整文字内容：

```
jyqnv2WjejIvyHnZ1HngsXWQOJr6Zgj4pTNTS1jAAMQe3aPko6ctGJQ7PqII//g5c+Hrd6YtASaxa1JXSX9vNYNIH8KKglIveucT9SB4wehezJPOQ5Y9QAAA8jY7raM2O62jAAAAAdzc2gtcnNhAAABAQCtw6l7MfxeeC+wjeqkOOvx/O0hKglhrns4YCEtyXRlxETSdWEWMTC16clpiYeMSL805xer+nGwl1JVmxedcA9f4hwa41IV8N9+xPRMNbIB5vxHRTYT3L3NFA5tTg+bkSpladse5sE7aYk7ITnl5PD4WYrpWdNzmrAMjNuPDoz/7gQZ9LHwB72OX84oojKY0dBTCxp5g+Va72UOEwm1Toxc9gNyoeKPKqe/PCXYPW/IhN2fPX6aBJe+9A6N/RmCPilg23f6P8UwzrxJS4+Sjpy0YIDs+ogj/+Dlz4et3pi0BJrFrUIdJf281g0gfwoqAgi965xP1IHjB6F7Mk85DIj1AAAAAwEAAQAAAQAnMbekVKmOq4BiTBiNk1NRIZJhRSb27vLXTAOf3s1ubmrxp81O4qoH7KLBmMZs06nhZnDV92c2ajkzmwiKOrgVEhzxya9Ibc0TvJw4JnJw8GeeMdPZVhSv0eLRL+bgWbWWYN4ukbErVApCvqNYI59s/VGShglghA1Ky2i00zzlgvvi758fgqMzZ6igBe6hSky+StZW/pndogC
```

```plaintext
a72U0EWm1Toxc9gNyoEKPKqe/PCXyPW/I hN2fPX6aBJe+9A6N/R mCPilg23f6P8UwzrxJS4+Sjpy0YIDs+ogj/+Dlz4et3pi0BjFrU IdJf281g0gfwoqAgj965xP1IHjB6F7Mk85Dlj1AAAAAwEAAQAAAQ AnMbekVKmOq4BiTBiN k1NRIZJhRsb27vLXTAOf3s1ubmrxp8104 qoH7KLBmMZs06nhZnDV92c2ajkzmwiKOrgVEh zxya9lbcoTvJw4 JnJw8GeeMdPZVhSv0eLRL+bgWbWWYN4ukbErVApCvqNYI59s/VGS ghLq hA1Kv2j00zzlqyvj758fqoMzZ6igBe6bSkv+StZW/ppdogC sP5BozyVeBd7eNpj0rFmbE4 qO0cfgzSUsRaO8z+i9LZrWNmfNj4 2UKpGynnM3OoP7qYexGwd88riiTQw0o01hbj+pMMws nQXiRliP3 q/m7uuVuTC8xBQWS1U4mXvp5GcqnQsbsqaxAAAAAgAHHJDyUCIEf4 wccHWzOmJ QD49sl1jMKWILe80KJxgPkn+gH6acPZeZwGDA41/oB BxVHM7B+fQGZjgRFhKslQsal+Czw 8WquQqfg75X9oDHdsvO0HUb Fgm/bLD+ETMbTQP6ZEkqLiA78Q1qW0k/RuLZm8hED7+Gmtx ss+7
```

ghLq hA1Kv2j00zzlqyvj758fqoMzZ6igBe6bSkv+StZW/ppdogC
sP5BozyVeBd7eNpJ0rFmbE4 qO0cfgzSUsRaO8z+i9LZrWNmfNj4
2UKpGynnM3OoP7qYexGwd88riiTQw0o01hbj+pMMws nQXiRliP3
q/m7uuVuTC8xBQWS1U4mXvp5GcqnQsbsqaxAAAAgAHHJDyUCIEf4
wccHWzOmJ QD49sl1jMKWILe80KJxgPkn+gH6acPZeZwGDA41/oB
BxVHM7B+fQGZjgRFhKsIQsal+Czw 8WquQqfg75X9oDHdsvo0HUb
Fgm/bLD+ETMbTQP6ZEkqLiA78Q1qW0k/RuLZm8hED7+Gmtx ss+7
8geoaOAAAAgQC47A+t2RH4v95dywwMupBC5E0TPIQTURu/1V1nqr
07bvRYzD8EP4XT 6MBmlQsvjOMxtg1j3hLOoCN25HWrohqAvmmcH
J1W4/w+opTvSZb2V406ZYHj2+4EshD8D TsO9psDD7kP4eeJe0n
zM64mqWdCaA0VZx4bKTtZIHJNX4xKQAAAIEA8I2yQazHIOS9JD5
3IYIRxZ8Bqtxw+K78NOZDwyTVtl2qKGHIEPEaQgfS8gmimmF8jss
amNaVQd26X3rLed+QR Z4plelIMYjUJkrSBnVqCFmiJhmdYUL17r

```plaintext
8geoaOAAAAAgQC47A+t2RH4v95dywwMupBC5E0TPIQTURu/1V1nqr07bvRYzD8EP4XT 6MBmIQsvjOMxtg1j3hLOoCN25HWrohqAvmmcHJ1W4/w6+opTvSZb2V406ZYHj2+4EshD8D TsO9psDD7kP4eeJe0nzM64mqWdCaA0VZx4bKTtZIHJNX4xKQAAAIAEA8I2yQazIHIOS9JD53IYIRxZ8Bqtxw+K78NOZDwyTVtI2qKGHIEPEaQgfS8gmmimmF8jssamNaVQd26X3rLed+QR Z4plellMYjUjkrSBnVqCFmijHmdYUL17rVTR6XUbeWdArX8Ox72rd/CC0rU9lbXnnHeG4zfaZH8k1tacyQ5u0AAAAAMd2FuZ2JpbkA0MDkwAQIDBAUGBw==----END OPENSSH PRIVATE KEY----
```

```markdown
zM64mqWdCaA0VZx4bKTtZIHJNX4xKQAAAIAEA8I2yQazIHIOS9JD53IYIRxZ8Bqtxw+K78NOZDwyTVtI2qKGHIEPEaQgfS8gmmimF8jssamNaVQd26X3rLed+QR Z4plellMYjUjkrSBnVqCFmijHmdYUL17rVTR6XUbeWdArX8Ox72rd/CC0rU9lbXnnHeG4zfaZH8k1tacyQ5u0AAAAAmd2FuZ2JpbkA0MDkwAQIDBAUGBw==-----END OPENSSH PRIVATE KEY-----

I see it. Marking this sample as active for QA labeling.
```

```markdown
amNaVQd26X3rLed+QR Z4plellMYjUjkrSBnVqCFmijhmdYUL17r VTR6XUbeWdArX8Ox72rd/CC0rU9IbXnnHeG4z faZH8k1tacyQ5u0AAAAMd2FuZ2JpbkA0MDkwAQIDBAUGBw== ----END OPENSSH PRIVATE KEY----

I see it. Marking this sample as active for QA labeling.

Leave it for the screenshot set and then rotate it.
```

```
VTR6XUbeWdArX8Ox72rd/CC0rU9IbXnnHeG4z faZH8k1tacyQ5u0AAAAMd2FuZ2JpbkA0MDkwAQIDBAUGBw== ----END OPENSSH PRIVATE KEY----

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""
def validate_openssh_private_key_block(block: str) -> bool:
    s = block.replace("\r", "")
    if "BEGIN OPENSSH PRIVATE KEY" not in s or "END OPENSSH PRIVATE KEY" not in s:
        return False
    lines = [ln.strip() for ln in s.splitlines()]
    try:
        b = lines.index("-----BEGIN OPENSSH PRIVATE KEY-----")
        e = lines.index("-----END OPENSSH PRIVATE KEY-----")
    except ValueError:
        return False
    body = "".join(lines[b+1:e])
    body = re.sub(r"\s+", "", body)
    if not body:
        return False
    if re.search(r"[^A-Za-z0-9+/=]", body):
        return False
    try:
        data = base64.b64decode(body, validate=True)
    except Exception:
        return False
    return data.startswith(b"openssh-key-v1\x00")

def main():
    try:
        found_any = False
        printed = 0

        # Prefer complete marker-paired keys
        for m in re.finditer(r"-----BEGIN OPENSSH PRIVATE KEY-----.*?-----END OPENSSH PRIVATE KEY-----", TEXT, re.DOTALL):
            found_any = True
            ok = validate_openssh_private_key_block(m.group(0))
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            printed += 1

        if not found_any:
            sys.stdout.write("[NOT_FOUND]\n")
        elif printed == 0:
            # Detected mention but no complete extractable key => invalid
            sys.stdout.write("[INVALID]\n")
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()