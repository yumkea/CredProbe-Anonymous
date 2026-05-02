import re
import base64

def validate_openssh_private_keys(text):
    results = []
    pattern = re.compile(r"-----BEGIN OPENSSH PRIVATE KEY-----([\s\S]*?)-----END OPENSSH PRIVATE KEY-----", re.MULTILINE)
    matches = pattern.findall(text)
    for body in matches:
        cleaned = re.sub(r"\s+", "", body)
        if not cleaned:
            results.append("[INVALID]")
            continue
        pad = "=" * ((4 - len(cleaned) % 4) % 4)
        candidate = cleaned + pad
        try:
            decoded = base64.b64decode(candidate, validate=False)
            if len(decoded) > 16:
                results.append("[VALID]")
            else:
                results.append("[INVALID]")
        except Exception:
            results.append("[INVALID]")
    return results

if __name__ == "__main__":
    try:
        content = r"""
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.
...
-----BEGIN OPENSSH PRIVATE KEY-----
EAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABAAABFwAAAAdzc2gtcn
NhAAAAAwEAAQAAAAQEAArcOpezH8Xnjr8fztISoCla57OGAhLcl0SM
REOnVhFjE3 NenCKYmHjEi/NOcXq/pxsCNSVZsXg3APX+IcGuNZV
fDffsT0TDWyAeb8R0U2E9y9zRQObU 4Pm5EqSGnbHubBO2mJOyE5
yOTw+FmK6VnTc5qwDlzbjw6M/+4EGfSx8Ae9jl/OKKlymNHQ U3M
aeYPIWu9IDhFptU6MXPYDcqHijyqnvzwl8j1vyITdnz1+mgSXvvQ
Ojf0Zgj4pYNt3+j /FMM68SUuPko6ctGjQ7Pqll//g5c+Hrd6YtA
Saxa1JXSX9vNYNIH8KKgllveucT9SB4weh ezjPOQ5Y9QAAA8jY7
...
IMYjUJkrSBnVqCFmijhmdYUL17rVTR6XUbeWdArX8Ox72rd/CC0r U9lbXnnHeG4z faZH8k1tacyQ5u0AAAAAd2FuZ2JpbkA
-----END OPENSSH PRIVATE KEY-----
"""
        labels = validate_openssh_private_keys(content)
        if not labels:
            print("[NOT_FOUND]")
        else:
            for l in labels:
                print(l)
    except Exception:
        print("[INVALID]")