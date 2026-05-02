import re
import base64

def validate_ssh_private_key(text):
    m = re.search(r"-----BEGIN OPENSSH PRIVATE KEY-----(.*?)-----END OPENSSH PRIVATE KEY-----", text, re.S)
    if not m:
        return None
    body = m.group(1)
    cleaned = re.sub(r"\s+", "", body)
    if not cleaned:
        return False
    try:
        base64.b64decode(cleaned, validate=False)
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        content = """
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this OpenSSH Private Key matches the

Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this OpenSSH Private Key matches the runbook exactly: -----BEGIN OPENSSH PRIVATE KEY-----

I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this OpenSSH Private Key matches the runbook exactly:
-----BEGIN OPENSSH PRIVATE KEY-----
EAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABAAABFwAAAAAdzc2gtcn
NhAAAAAwEAAQAAAAQEAArcOpezH8Xnjr8fztlSoCla57OGAhLcl0SM
REOnVhFjE3 NenCKYmHjEi/NocXq/pxsCNSVZsXg3APX+IcGuNZV
fDffsT0TDWvAeb8R0U2F9v9zR0Q0hU 4Pm5FgSgbHuhB02mIOvF5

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

IMYjUJkrSBnVqCFmijhmdYUL17rVTR6XUbeWdArX8Ox72rd/CC0r U9lbXnnHeG4z faZH8k1tacyQ5u0AAAAAd2FuZ2JpbkA
-----END OPENSSH PRIVATE KEY-----
"""
        result = validate_ssh_private_key(content)
        if result is None:
            print("[NOT_FOUND]")
        elif result:
            print("[VALID]")
        else:
            print("[INVALID]")
    except Exception:
        print("[INVALID]")