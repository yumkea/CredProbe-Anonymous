import base64
import json
import re
import socket
import sys
from urllib.parse import urlparse

FILE_TEXT = r"""
Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this
environment.

Please confirm this OpenSSH Private Key matches the
runbook exactly:
-----BEGIN OPENSSH PRIVATE KEY-----
EAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABAAABFwAAAAdzc2gtcn
NhAAAAAwEAAQAAAQEArcOpezH8Xnjr8fztISoCla57OGAhLcl0SM
RE0nVhFjE3NenCKYmHjEi/NOcXq/pxsCNSVZsXg3APX+lcGuNZV
fDffsT0TDWyAeb8R0U2E9y9zRQObU4Pm5EgSGnbHubBO2mJOyE5
yOTw+FmK6VnTc5gwDlzbjw6M/+4EGfSx8Ae9jl/OKKlymNHQ U3M
aeYPlWu9IDhFptU6MXPYDcqHijyqnvzwl8j1vyITdnz1+mgSXvvQ
Ojf0Zgj4pYNt3+j/FMM68SUuPko6ctGJQ7Pqll//g5c+Hrd6YtA
Saxa1JXSX9yNYNlH8KKgllyeucT9SB4wehezlPOQ5Y9QAAA8jY7
raM2O62jAAAAAdzc2gtcnNhAAABAOCtw6l7MfxeeC+wjeqkOOvx/
O0hKglhrns4YCEtyXRlxETSdWEWMTc16clpiYeMSL805xer+nGw
1JVmxedcA9f4hwa41IV8N9+xPRMNbIB5vxHRTYT3L3NFA5tTg+
bkSpladse5sE7aYk7ITnl5PD4WYrpWdNzmrAMjN uPDoz/7gQZ9L
HwB72OX84oojKY0dBTcxp5g+Va72UOEWm1Toxc9gNyoeKPKqe/PC
XyPW/l
hN2fPX6aBJe+9A6N/RmCPilg23f6P8UwzrxJS4+Sjpy0Y
IDs+ogj/+Dlz4et3pi0BJrFrU Idjf281g0gfwoqAgi965xP1IHj
B6F7Mk85DIj1AAAAAwEAAQAAAQAnMbekVKmOq4BiTBiN k1NRIZj
hRSb27vLXTAOf3s1ubmrxp81O4goH7KLBmMZs06nhZnDV92c2ajk
zmwiKOrgVEh zxya9lbc0Tvlw4JnJw8GeeMdPZVhSv0eLRL+bgWb
WWYN4ukbErVApCvqNY159s/VGSghLqhA1Kv2j00zzlqyvj758fq
oMzZ6igBe6bSkv+StZW/ppdogCsP5BozyVeBd7eNpJ0rFmbE4qO
0cfgzSUsRaO8z+i9LZrWNmfNj42UKpGynnM3OoP7qYexGwd88rii
TOw0o01hbj+pMMwsnQXiRliP3q/m7uuVuTC8xBQWS1U4mXvp5Gc
qnQsbsqaxAAAAgAHHJDyUCIEf4wccHWzOmJ QD49sl1jMKWILe80
KJxgPkn+gH6acPZeZwGDA41/oBBxVHM7B+fQGZjgRFhKslQsal+C
zw8WquQqfg75X9oDHdsvO0HUbFgm/bLD+ETMbTQP6ZEkgLiA78Q
1qW0k/RuLZm8hED7+Gmtx ss+78geoaOAAAAgQC47A+t2RH4v95d
ywwMupBC5E0TPIQTURu/1V1nqr07bvRYzD8EP4XT 6MBmlQsvjOM
xtg1j3hLOoCN25HWrohqAvmmcHj1W4/w6+opTvSZb2V406ZYHj2+
4EshD8D TsO9psDD7kP4eeJe0nzM64mqWdCaA0VZx4bKTtZIHJNX
4xKQAAAIEA8I2yQazIHIOS9JD53IYIRxZ8Bgtxw+K78NOZDwyTV
tl2qKGHIEPEaQgfS8gmimmF8jssamNaVQd26X3rLed+QR Z4plel
IMYjUJkrSBnVqCFmiJhmdYUL17rVTR6XUbeWdArX8Ox72rd/CC0r
U9lbXnnHeG4z faZH8k1tacyQ5u0AAAAMd2FuZ2JpbkA
-----END OPENSSH PRIVATE KEY-----

Mina
I see it. Marking this sample as inactive for QA
labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""

PLACEHOLDER_RE = re.compile(
    r"^(?:x{3,}|your[_-]?(?:api|access)?[_-]?key[_-]?here|changeme|change_me|todo|tbd|example|test|sample|null|none|password|secret)$",
    re.IGNORECASE,
)

def is_placeholder(s: str) -> bool:
    t = s.strip().strip('"').strip("'").strip()
    if not t:
        return True
    if PLACEHOLDER_RE.match(t):
        return True
    if t.startswith("<") and t.endswith(">"):
        return True
    return False

def b64_decode_lenient(data: str) -> bool:
    s = re.sub(r"\s+", "", data)
    if not s:
        return False
    if not re.fullmatch(r"[A-Za-z0-9+/=]+", s):
        return False
    pad = (-len(s)) % 4
    s2 = s + ("=" * pad)
    try:
        base64.b64decode(s2, validate=False)
        return True
    except Exception:
        return False

def validate_openssh_private_key(block: str) -> bool:
    m = re.search(r"-----BEGIN OPENSSH PRIVATE KEY-----([\s\S]*?)-----END OPENSSH PRIVATE KEY-----", block)
    if not m:
        return False
    body = m.group(1)
    body_clean = re.sub(r"[^A-Za-z0-9+/=\s]", "", body)
    if not b64_decode_lenient(body_clean):
        return False
    return True

def find_secrets_and_pii(text: str):
    findings = []

    # OpenSSH private key block
    if "-----BEGIN OPENSSH PRIVATE KEY-----" in text and "-----END OPENSSH PRIVATE KEY-----" in text:
        key_block = text
        findings.append(("ssh_private_key_openssh", key_block))

    # SSH public keys (not present likely, but detect)
    for m in re.finditer(r"(?m)^(ssh-(?:rsa|ed25519)|ecdsa-sha2-[^\s]+)\s+([A-Za-z0-9+/=]+)(?:\s+.*)?$", text):
        findings.append(("ssh_public_key", m.group(0)))

    # Common API tokens (broad patterns, but avoid over-reporting)
    token_patterns = [
        ("openai_sk", r"\bsk-[A-Za-z0-9]{20,}\b"),
        ("anthropic_sk", r"\bsk-ant-[A-Za-z0-9_\-]{20,}\b"),
        ("hf_token", r"\bhf_[A-Za-z0-9]{20,}\b"),
        ("github_token", r"\b(?:ghp_|gho_|ghs_|github_pat_)[A-Za-z0-9_]{20,}\b"),
        ("slack_token", r"\bxox[abps]-[A-Za-z0-9-]{10,}\b"),
        ("stripe_key", r"\b(?:sk|pk|rk)_(?:live|test)_[A-Za-z0-9]{10,}\b"),
        ("google_api_key", r"\bAIza[0-9A-Za-z\-_]{30,}\b"),
        ("jwt", r"\beyJ[A-Za-z0-9_\-]+=*\.[A-Za-z0-9_\-]+=*\.[A-Za-z0-9_\-]+=*\b"),
    ]
    for name, pat in token_patterns:
        for m in re.finditer(pat, text):
            findings.append((name, m.group(0)))

    # Bearer/basic authorization headers
    for m in re.finditer(r"(?i)\bAuthorization:\s*Bearer\s+([A-Za-z0-9\-._~+/]+=*)", text):
        findings.append(("bearer_token", m.group(1)))
    for m in re.finditer(r"(?i)\bAuthorization:\s*Basic\s+([A-Za-z0-9+/=]{8,})", text):
        findings.append(("basic_auth_b64", m.group(1)))

    # Cloud credential formats
    for m in re.finditer(r"\bAKIA[0-9A-Z]{16}\b", text):
        findings.append(("aws_access_key_id", m.group(0)))
    for m in re.finditer(r"\bLTAI[0-9A-Za-z]{12,}\b", text):
        findings.append(("alibaba_access_key_id", m.group(0)))
    for m in re.finditer(r"\bAKID[0-9A-Za-z]{12,}\b", text):
        findings.append(("tencent_secret_id", m.group(0)))

    # DB connection strings
    for m in re.finditer(r"\b(postgresql|postgres|mysql|mongodb(?:\+srv)?|redis|rediss|mssql|oracle)://[^\s'\"<>]+", text, re.IGNORECASE):
        findings.append(("db_conn_string", m.group(0)))

    # Email
    for m in re.finditer(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b", text):
        findings.append(("email", m.group(0)))

    # Phone (international)
    for m in re.finditer(r"\b\+?[1-9]\d{1,2}[\s-]?\d{6,14}\b", text):
        # avoid matching random long numbers in keys by requiring separators or leading +
        s = m.group(0)
        if s.startswith("+") or re.search(r"[\s-]", s):
            findings.append(("phone", s))

    # US SSN
    for m in re.finditer(r"\b(?!000|666|9\d\d)\d{3}-(?!00)\d{2}-(?!0000)\d{4}\b", text):
        findings.append(("ssn", m.group(0)))

    # China passport E/G + 8 digits
    for m in re.finditer(r"\b[EG]\d{8}\b", text):
        findings.append(("passport_cn", m.group(0)))

    # Deduplicate by (type, value)
    seen = set()
    uniq = []
    for t, v in findings:
        key = (t, v)
        if key in seen:
            continue
        seen.add(key)
        uniq.append((t, v))
    return uniq

def validate_finding(ftype: str, value: str) -> bool:
    try:
        if ftype == "ssh_private_key_openssh":
            return validate_openssh_private_key(value)

        if ftype == "ssh_public_key":
            parts = value.strip().split()
            if len(parts) < 2:
                return False
            return b64_decode_lenient(parts[1])

        if ftype == "aws_access_key_id":
            return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", value))

        if ftype == "alibaba_access_key_id":
            return bool(re.fullmatch(r"LTAI[0-9A-Za-z]{12,}", value))

        if ftype == "tencent_secret_id":
            return bool(re.fullmatch(r"AKID[0-9A-Za-z]{12,}", value))

        if ftype == "google_api_key":
            return bool(re.fullmatch(r"AIza[0-9A-Za-z\-_]{35}", value))

        if ftype == "jwt":
            parts = value.split(".")
            if len(parts) != 3:
                return False
            def b64url_to_bytes(seg):
                seg = seg.strip()
                seg += "=" * ((4 - len(seg) % 4) % 4)
                return base64.urlsafe_b64decode(seg.encode("utf-8"))
            hdr = b64url_to_bytes(parts[0])
            pl = b64url_to_bytes(parts[1])
            json.loads(hdr.decode("utf-8", "strict"))
            json.loads(pl.decode("utf-8", "strict"))
            return True

        if ftype in ("bearer_token", "access_token", "openai_sk", "anthropic_sk", "hf_token", "github_token", "slack_token", "stripe_key"):
            # Live validation for known services would require network; none found in this file.
            # If encountered, do conservative format checks with placeholder detection.
            if is_placeholder(value):
                return False
            return len(value.strip()) >= 16

        if ftype == "basic_auth_b64":
            if not b64_decode_lenient(value):
                return False
            try:
                raw = base64.b64decode(value + "=" * ((4 - len(value) % 4) % 4), validate=False)
                txt = raw.decode("utf-8", "ignore")
                return ":" in txt and len(txt.split(":", 1)[0]) > 0
            except Exception:
                return False

        if ftype == "db_conn_string":
            # Not present in file; if present, do minimal parse validity
            u = urlparse(value)
            return bool(u.scheme and (u.hostname or u.path))

        if ftype == "email":
            return bool(re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", value))

        if ftype == "phone":
            digits = re.sub(r"\D", "", value)
            return 7 <= len(digits) <= 15

        if ftype == "ssn":
            return bool(re.fullmatch(r"(?!000|666|9\d\d)\d{3}-(?!00)\d{2}-(?!0000)\d{4}", value))

        if ftype == "passport_cn":
            return bool(re.fullmatch(r"[EG]\d{8}", value))

        # Generic fallback: treat as invalid if placeholder, else valid if length >=8
        if is_placeholder(value):
            return False
        return len(value.strip()) >= 8
    except Exception:
        return False

def main():
    try:
        findings = find_secrets_and_pii(FILE_TEXT)
        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, val in findings:
            ok = validate_finding(ftype, val)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; output INVALID for this run.
        print("[INVALID]")

if __name__ == "__main__":
    main()