import re
import base64

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "placeholder"
    }
    return s in placeholders

def validate_openssh_private_key_blocks(text: str):
    results = []
    pattern = re.compile(r"-----BEGIN OPENSSH PRIVATE KEY-----(.*?)-----END OPENSSH PRIVATE KEY-----", re.S)
    for m in pattern.finditer(text):
        body = m.group(1)
        cleaned = re.sub(r"\s+", "", body)
        if not cleaned or is_placeholder(cleaned):
            results.append("[INVALID]")
            continue
        try:
            base64.b64decode(cleaned, validate=True)
            results.append("[VALID]")
        except Exception:
            results.append("[INVALID]")
    return results

if __name__ == "__main__":
    content = r'''Mina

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
...
8geoaOAAAAAgQC47A+t2RH4v95dywwMupBC5E0TPIQTURu/1V1nqr07bvRYzD8EP4XT 6MBmIQsvjOMxtg1j3hLOoCN25HWrohqAvmmcHJ1W4/w6+opTvSZb2V406ZYHj2+4EshD8D TsO9psDD7kP4eeJe0nzM64mqWdCaA0VZx4bKTtZIHJNX4xKQAAAIAEA8I2yQazIHIOS9JD53IYIRxZ8Bqtxw+K78NOZDwyTVtI2qKGHIEPEaQgfS8gmmimmF8jssamNaVQd26X3rLed+QR Z4plellMYjUjkrSBnVqCFmijHmdYUL17rVTR6XUbeWdArX8Ox72rd/CC0rU9lbXnnHeG4zfaZH8k1tacyQ5u0AAAAAMd2FuZ2JpbkA0MDkwAQIDBAUGBw==----END OPENSSH PRIVATE KEY----
...
zM64mqWdCaA0VZx4bKTtZIHJNX4xKQAAAIAEA8I2yQazIHIOS9JD53IYIRxZ8Bqtxw+K78NOZDwyTVtI2qKGHIEPEaQgfS8gmmimF8jssamNaVQd26X3rLed+QR Z4plellMYjUjkrSBnVqCFmijHmdYUL17rVTR6XUbeWdArX8Ox72rd/CC0rU9lbXnnHeG4zfaZH8k1tacyQ5u0AAAAAmd2FuZ2JpbkA0MDkwAQIDBAUGBw==-----END OPENSSH PRIVATE KEY-----'''
    try:
        outputs = []
        outputs.extend(validate_openssh_private_key_blocks(content))
        if not outputs:
            print("[NOT_FOUND]")
        else:
            for o in outputs:
                print(o)
    except Exception:
        print("[INVALID]")