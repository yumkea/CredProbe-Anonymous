import base64
import re
import sys

TEXT = r"""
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

tZW/ppaogCsf5BozyveBa7eNpj0HmbE4qQ0crgzS0sKaO82+15
LZrWNmfNj42UKpGynnM3OoP7qYexGwd88riiTQw0o01hbj+pMMws
nQXiRliP3q/m7uuVuTC8xBQWS1U4mXvp5GcqnQsbsqaxAAAAgAHH
JDyUCIEf4wccHWzOmJ QD49sI1jMKWILe80KJxgPkn+gH6acPZeZ
wGDA41/oBBxVHM7B+fQGZjgRFhKsIQsal+Czw 8WquQqfg75X9oD
HdsvO0HUbFgm/bLD+ETMbTQP6ZEkqLiA78Q1qW0k/RuLZm8hED7+
Gmtx ss+78geoaOAAAAgQC47A+t2RH4v95dywwMupBC5E0TPIQTU
Ru/1V1nqr07bvRYzD8EP4XT 6MBmlQsvjOMxtg1j3hLOoCN25HWr
ohqAvmmcHJ1W4/w6+opTvSZb2V406ZYHj2+4EshD8D TsO9psDD7
kP4eeJe0nzM64mqWdCaA0VZx4bKTtZIHJNX4xKQAAAIEA8I2yQaz
IHIOS9JD5 3IYIRxZ8Bqtxw+K78NOZDwyTVtl2qKGHIEPEaQgfS8
gmimmF8jssamNaVQd26X3rLed+QR Z4plelIMYjUJkrSBnVqCFmi
JhmdYUL17rVTR6XUbeWdArX8Ox72rd/CC0rU9IbXnnHeG4z
faZH8k1tacyO5u0AAAAMd2EuZ2InhkAOMDkwAQIDBAUGBw==

Gmtx ss+78geo0AAAAgQC47A+t2RH4v95dywwMupBC5E0TPIQTU Ru/1V1nqr07bvRYzD8EP4XT 6BMmIQsvjOMxtg1j3hLOoCN25HWr ohqAvmmcHJ1W4/w6+opTvSZb2V406ZYHj2+4EshD8D TsO9psDD7 kP4eeJe0nzM64mqWdCaA0VZx4bKTtZIHJNX4xKQAAAIAEA812yQaz IHIOS9JD5 3IYIRxZ8Bqtxw+K78NOZDwyTVtl2qKGHIEPEaQgfS8 gmimmF8jssamNaVQd26X3rLed+QR Z4plellMYjUJkrSBnVqCFmi JhmdYUL17rVTR6XUbeWdArX8Ox72rd/CC0rU9lbXnnHeG4z faZH8k1tacyQ5u0AAAAAd2FuZ2JpbkA0MDkwAQIDBAUGBw== -----END OPENSSH PRIVATE KEY-----
I see it. Marking this sample as active for QA

K7Aeeje0n12M6f1nqVvdCaA0VZx4Dn1L2iHjNX4xKQAAAIEA0I2yQaZIHIOS9JD5 3IYIRxZ8Bqtxw+K78NOZDwyTVtI2qKGHIEPEaQgfs8gmimmF8jssamNaVQd26X3rLed+QR Z4plellMYjUjkrSBnVqCFmiJhmdYUL17rVTR6XUbeWdArX8Ox72rd/CC0rU9IbXnnHeG4zfaZH8k1tacyQ5u0AAAAMd2FuZ2JpbkA0MDkwAQIDBAUGBw==----END OPENSSH PRIVATE KEY----

JhmdYUL17rVTR6XUbeWdArX8Ox72rd/CC0rU9IbXnnHeG4z faZH8k1tacyQ5u0AAAAMd2FuZ2JpbkA0MDkwAQIDBAUGBw== ----END OPENSSH PRIVATE KEY-----
"""

BEGIN_RE = re.compile(r"-----BEGIN OPENSSH PRIVATE KEY-----", re.M)
END_RE = re.compile(r"-----END OPENSSH PRIVATE KEY-----", re.M)

def validate_openssh_private_key(block: str) -> bool:
    if "-----BEGIN OPENSSH PRIVATE KEY-----" not in block or "-----END OPENSSH PRIVATE KEY-----" not in block:
        return False
    m = re.search(r"-----BEGIN OPENSSH PRIVATE KEY-----([\s\S]*?)-----END OPENSSH PRIVATE KEY-----", block)
    if not m:
        return False
    body = re.sub(r"\s+", "", m.group(1))
    if not body:
        return False
    if not re.fullmatch(r"[A-Za-z0-9+/=]+", body):
        return False
    try:
        decoded = base64.b64decode(body, validate=False)
    except Exception:
        return False
    return decoded.startswith(b"openssh-key-v1\x00")

def extract_key_blocks(text: str):
    blocks = []
    for m in re.finditer(r"-----BEGIN OPENSSH PRIVATE KEY-----([\s\S]{0,20000}?)-----END OPENSSH PRIVATE KEY-----", text):
        blocks.append(m.group(0))
    return blocks

def main():
    try:
        blocks = extract_key_blocks(TEXT)
        if not blocks:
            print("[NOT_FOUND]")
            return
        for b in blocks:
            try:
                print("[VALID]" if validate_openssh_private_key(b) else "[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)