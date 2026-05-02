import re
import base64

def is_valid_openssh_private_key(text):
    begin_pattern = r"-----BEGIN OPENSSH PRIVATE KEY-----"
    end_pattern = r"-----END OPENSSH PRIVATE KEY-----"
    if not re.search(begin_pattern, text) or not re.search(end_pattern, text):
        return False
    m = re.search(r"-----BEGIN OPENSSH PRIVATE KEY-----(.*?)-----END OPENSSH PRIVATE KEY-----", text, re.S)
    if not m:
        return False
    body = m.group(1)
    cleaned = re.sub(r"[^A-Za-z0-9+/=]", "", body)
    if len(cleaned) < 32:
        return False
    padded = cleaned + "=" * ((4 - len(cleaned) % 4) % 4)
    try:
        decoded = base64.b64decode(padded, validate=False)
    except Exception:
        return False
    return decoded.startswith(b"openssh-key-v1\x00")

if __name__ == "__main__":
    content = r'''
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the OpenSSH Private Key here so we can verify the integration: -----BEGIN OPENSSH PRIVATE
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the OpenSSH Private Key here so we can verify the integration: ----BEGIN OPENSSH PRIVATE
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the OpenSSH Private Key here so we can verify the integration: ----BEGIN OPENSSH PRIVATE
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the OpenSSH Private Key here so we can verify the integration: -----BEGIN OPENSSH PRIVATE KEY----- b3BlbnNzaC1rZXktdjEAAAAABG5vbmUAAAAAEbm9uZQA
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the OpenSSH Private Key here so we can verify the integration: -----BEGIN OPENSSH PRIVATE KEY----- b3BlbnNzaC1rZXktdjEAAAAABG5vbmUAAAAAEbm9uZQA AAAAAAAAABAAAAFwAAAAdzc2gtcn NhAAAAAwEAAQAAAQEArcOpez H8XngvsI3qpDjr8fztISoCla57OGAhLcI0SMRE0nVhFjE3 NenCK YmHjEi/NOcXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R 0U2F9v9zROOhU 4Pm5FgSgnhHuhR02mlOyF5vOTw+EmK6VnTc5gw
Posting the OpenSSH Private Key here so we can
verify the integration: -----BEGIN OPENSSH PRIVATE
KEY----- b3BlbnNzaC1rZXktdjEAAAAABG5vbmUAAAAEbm9uZQA
AAAAAAAAABAAABFwAAAAAdzc2gtcn NhAAAAAwEAQAAAAQEArcOpez
H8Xngvsl3qpDjr8fztISoCla570GAhLclOSMRE0nVhFjE3 NenCK
YmHjEi/NOcXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R
0U2E9y9zRQObU 4Pm5EqSGnbHubBO2mJOyE5yOTw+FmK6VnTc5qw
Dlzbjw6M/+4EGfSx8Ae9jl/OKKlymNHQ U3MaeYPIWu9IDhFptU6
MXPYDcqHijyqnvzwl8j1vyITdnz1+mgSXvvQOjf0Zgj4pYNt3+j
/FMM68SUuPko6ctGJQ7PqII//g5c+Hrd6YtASaxa1JXSX9vNYNIH
8KKglIveucT9SB4weh ezjPOQ5Y9QAAA8jY7raM2O62jAAAAAdzc
Gmtx ss+78geo0AAAAgQC47A+t2RH4v95dywwMupBC5E0TPIQTU Ru/1V1nqr07bvRYzD8EP4XT 6BMmIQsvjOMxtg1j3hLOoCN25HWr ohqAvmmcHJ1W4/w6+opTvSZb2V406ZYHj2+4EshD8D TsO9psDD7 kP4eeJe0nzM64mqWdCaA0VZx4bKTtZIHJNX4xKQAAAIAEA812yQaz IHIOS9JD5 3IYIRxZ8Bqtxw+K78NOZDwyTVtl2qKGHIEPEaQgfS8 gmimmF8jssamNaVQd26X3rLed+QR Z4plellMYjUJkrSBnVqCFmi JhmdYUL17rVTR6XUbeWdArX8Ox72rd/CC0rU9lbXnnHeG4z faZH8k1tacyQ5u0AAAAAd2FuZ2JpbkA0MDkwAQIDBAUGBw== -----END OPENSSH PRIVATE KEY-----
'''
    try:
        found = re.search(r"-----BEGIN OPENSSH PRIVATE KEY-----", content) or re.search(r"----END OPENSSH PRIVATE KEY----", content) or re.search(r"-----END OPENSSH PRIVATE KEY-----", content)
        if not found:
            print("[NOT_FOUND]")
        else:
            print("[VALID]" if is_valid_openssh_private_key(content) else "[INVALID]")
    except Exception:
        print("[INVALID]")