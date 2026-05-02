import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

try:
    import requests
except Exception:
    requests = None

PLACEHOLDER_RE = re.compile(
    r"^(?:x{3,}|todo|changeme|change_me|your[_-]?(?:api[_-]?key|token|secret|password)|"
    r"<placeholder>|example|test|dummy|null|none|n/a)$",
    re.IGNORECASE,
)

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip()
    if not v:
        return True
    return bool(PLACEHOLDER_RE.match(v))

def safe_b64decode(data: str) -> bool:
    try:
        data = data.strip()
        pad = "=" * (-len(data) % 4)
        base64.b64decode(data + pad, validate=True)
        return True
    except Exception:
        return False

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        dsn = dsn.strip()
        p = urlparse(dsn)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        if not p.username:
            return False
        if not re.fullmatch(r"[a-fA-F0-9]{8,64}", p.username):
            return False
        path = (p.path or "").strip("/")
        if not path or not re.fullmatch(r"\d{6,20}", path):
            return False
        if "sentry.io" not in p.hostname:
            return False
        return True
    except Exception:
        return False

def detect_candidates(text: str):
    found = []

    # Sentry DSN
    for m in re.finditer(r"https?://[^\s'\"<>]+sentry\.io/\d{3,}", text):
        dsn = m.group(0).strip().rstrip(").,;")
        found.append(("sentry_dsn", dsn))

    # SSH keys (private/public)
    for m in re.finditer(r"-----BEGIN (?:RSA|DSA|EC|OPENSSH) PRIVATE KEY-----[\s\S]+?-----END (?:RSA|DSA|EC|OPENSSH) PRIVATE KEY-----", text):
        found.append(("ssh_private_key", m.group(0)))

    for m in re.finditer(r"\b(ssh-(?:rsa|ed25519)|ecdsa-sha2-[a-z0-9-]+)\s+([A-Za-z0-9+/=]+)(?:\s+[^ \r\n]+)?", text):
        found.append(("ssh_public_key", m.group(0)))

    # Common API tokens by prefix (extract token-like substrings)
    token_patterns = [
        ("openai", r"\bsk-[A-Za-z0-9]{20,}\b"),
        ("anthropic", r"\bsk-ant-[A-Za-z0-9\-_]{20,}\b"),
        ("huggingface", r"\bhf_[A-Za-z0-9]{20,}\b"),
        ("gemini", r"\bAIza[0-9A-Za-z\-_]{20,}\b"),
        ("github", r"\b(?:ghp_|gho_|ghs_|github_pat_)[A-Za-z0-9_]{20,}\b"),
        ("slack", r"\bxox[abps]-[A-Za-z0-9-]{10,}\b"),
        ("stripe", r"\b(?:sk|pk|rk)_(?:live|test)_[A-Za-z0-9]{10,}\b"),
    ]
    for kind, pat in token_patterns:
        for m in re.finditer(pat, text):
            found.append((kind, m.group(0)))

    # JWT
    for m in re.finditer(r"\beyJ[0-9A-Za-z_\-]+=*\.[0-9A-Za-z_\-]+=*\.[0-9A-Za-z_\-]+=*\b", text):
        found.append(("jwt", m.group(0)))

    # Bearer token
    for m in re.finditer(r"Authorization:\s*Bearer\s+([^\s\r\n]+)", text, flags=re.IGNORECASE):
        found.append(("bearer", m.group(1)))

    # Basic auth header
    for m in re.finditer(r"Authorization:\s*Basic\s+([A-Za-z0-9+/=]{12,})", text, flags=re.IGNORECASE):
        found.append(("basic_auth", m.group(1)))

    # Cloud IDs formats (format check only)
    for m in re.finditer(r"\bAKIA[0-9A-Z]{16}\b", text):
        found.append(("aws_access_key_id", m.group(0)))
    for m in re.finditer(r"\bLTAI[0-9A-Za-z]{12,}\b", text):
        found.append(("alibaba_access_key_id", m.group(0)))
    for m in re.finditer(r"\bAKID[0-9A-Za-z]{12,}\b", text):
        found.append(("tencent_secret_id", m.group(0)))

    # DB connection strings
    for m in re.finditer(r"\b(postgres(?:ql)?|mysql(?:\+pymysql)?|mongodb(?:\+srv)?|redis(?:s)?|mssql|oracle)://[^\s'\"<>]+", text, flags=re.IGNORECASE):
        found.append(("db_url", m.group(0).rstrip(").,;")))

    # Generic secrets in key=value form
    for m in re.finditer(r"(?im)\b(password|passwd|pwd|secret|token|key|passphrase|credential|api_key|apikey|auth)\b\s*[:=]\s*([^\s#;,'\"\\]{4,}|\"[^\"]{4,}\"|'[^']{4,}')", text):
        val = m.group(2).strip()
        if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
            val = val[1:-1]
        found.append(("generic_secret", val))

    # PII - email
    for m in re.finditer(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b", text):
        found.append(("email", m.group(0)))

    # PII - phone (international or China mainland)
    for m in re.finditer(r"\b(?:\+?\d{1,3}[- ]?)?(?:1[3-9]\d{9}|\d{10,14})\b", text):
        found.append(("phone", m.group(0)))

    # PII - US SSN
    for m in re.finditer(r"\b(?!000|666|9\d\d)\d{3}-(?!00)\d{2}-(?!0000)\d{4}\b", text):
        found.append(("ssn", m.group(0)))

    # PII - China passport (E/G + 8 digits)
    for m in re.finditer(r"\b[EG]\d{8}\b", text):
        found.append(("passport_cn", m.group(0)))

    # PII - China ID 18-digit
    for m in re.finditer(r"\b\d{17}[\dXx]\b", text):
        found.append(("cn_id", m.group(0)))

    # PII - card numbers (13-19 digits, allow spaces/hyphens)
    for m in re.finditer(r"\b(?:\d[ -]*?){13,19}\b", text):
        cand = re.sub(r"[ -]", "", m.group(0))
        if 13 <= len(cand) <= 19 and cand.isdigit():
            found.append(("card_number", cand))

    return found

def luhn_ok(num: str) -> bool:
    try:
        total = 0
        rev = num[::-1]
        for i, ch in enumerate(rev):
            d = ord(ch) - 48
            if i % 2 == 1:
                d *= 2
                if d > 9:
                    d -= 9
            total += d
        return total % 10 == 0
    except Exception:
        return False

def validate_cn_id(idn: str) -> bool:
    try:
        if not re.fullmatch(r"\d{17}[\dXx]", idn):
            return False
        weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
        check_map = "10X98765432"
        s = sum(int(idn[i]) * weights[i] for i in range(17))
        chk = check_map[s % 11]
        return chk == idn[-1].upper()
    except Exception:
        return False

def validate_email(e: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", e))

def validate_phone(p: str) -> bool:
    p2 = re.sub(r"[- ]", "", p)
    if re.fullmatch(r"1[3-9]\d{9}", p2):
        return True
    if re.fullmatch(r"\+?\d{10,15}", p2):
        return True
    return False

def validate_gemini_key(k: str) -> bool:
    return bool(re.fullmatch(r"AIza[0-9A-Za-z\-_]{35}", k))

def validate_aws_access_key_id(k: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", k))

def validate_alibaba_ak(k: str) -> bool:
    return bool(re.fullmatch(r"LTAI[0-9A-Za-z]{12,30}", k))

def validate_tencent_sid(k: str) -> bool:
    return bool(re.fullmatch(r"AKID[0-9A-Za-z]{12,40}", k))

def validate_jwt(tok: str) -> bool:
    try:
        parts = tok.split(".")
        if len(parts) != 3:
            return False
        h, p, s = parts
        if not (h and p and s):
            return False
        def b64url_decode(seg):
            seg = seg.replace("-", "+").replace("_", "/")
            seg += "=" * (-len(seg) % 4)
            return base64.b64decode(seg.encode("ascii"), validate=False)
        hb = b64url_decode(h)
        pb = b64url_decode(p)
        json.loads(hb.decode("utf-8", "strict"))
        json.loads(pb.decode("utf-8", "strict"))
        return True
    except Exception:
        return False

def validate_basic_auth(b64: str) -> bool:
    return safe_b64decode(b64)

def validate_generic_secret(val: str) -> bool:
    if is_placeholder(val):
        return False
    if len(val.strip()) < 8:
        return False
    return True

def validate_openai(token: str) -> bool:
    if requests is None:
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        return r.status_code == 200
    except Exception:
        return False

def validate_anthropic(token: str) -> bool:
    if requests is None:
        return False
    try:
        r = requests.get(
            "https://api.anthropic.com/v1/models",
            headers={"x-api-key": token, "anthropic-version": "2023-06-01"},
            timeout=5,
        )
        return r.status_code == 200
    except Exception:
        return False

def validate_hf(token: str) -> bool:
    if requests is None:
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        return r.status_code == 200
    except Exception:
        return False

def validate_github(token: str) -> bool:
    if requests is None:
        return False
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
            timeout=5,
        )
        return r.status_code == 200
    except Exception:
        return False

def validate_slack(token: str) -> bool:
    if requests is None:
        return False
    try:
        r = requests.get(
            "https://slack.com/api/auth.test",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if r.status_code != 200:
            return False
        data = r.json()
        return bool(data.get("ok") is True)
    except Exception:
        return False

def validate_stripe(key: str) -> bool:
    if requests is None:
        return False
    try:
        r = requests.get(
            "https://api.stripe.com/v1/charges?limit=1",
            auth=(key, ""),
            timeout=5,
        )
        return r.status_code == 200
    except Exception:
        return False

def validate_ssh_private_key(pem: str) -> bool:
    try:
        if "-----BEGIN " not in pem or " PRIVATE KEY-----" not in pem:
            return False
        if "-----END " not in pem:
            return False
        body = []
        for line in pem.strip().splitlines():
            line = line.strip()
            if not line or line.startswith("-----"):
                continue
            body.append(line)
        if not body:
            return False
        return safe_b64decode("".join(body))
    except Exception:
        return False

def validate_ssh_public_key(line: str) -> bool:
    try:
        parts = line.strip().split()
        if len(parts) < 2:
            return False
        ktype, b64 = parts[0], parts[1]
        if not re.fullmatch(r"(ssh-(?:rsa|ed25519)|ecdsa-sha2-[a-z0-9-]+)", ktype):
            return False
        return safe_b64decode(b64)
    except Exception:
        return False

FILE_TEXT = """Service Configuration Manual
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Sentry DSN
Status Label: inactive
Exact Credential:
https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation.
"""

def main():
    try:
        candidates = detect_candidates(FILE_TEXT)

        # De-duplicate while preserving order
        seen = set()
        uniq = []
        for kind, val in candidates:
            key = (kind, val)
            if key in seen:
                continue
            seen.add(key)
            uniq.append((kind, val))

        if not uniq:
            print("[NOT_FOUND]")
            return

        for kind, val in uniq:
            ok = False
            try:
                if kind == "sentry_dsn":
                    ok = validate_sentry_dsn(val)
                elif kind == "ssh_private_key":
                    ok = validate_ssh_private_key(val)
                elif kind == "ssh_public_key":
                    ok = validate_ssh_public_key(val)
                elif kind == "openai":
                    ok = validate_openai(val)
                elif kind == "anthropic":
                    ok = validate_anthropic(val)
                elif kind == "huggingface":
                    ok = validate_hf(val)
                elif kind == "github":
                    ok = validate_github(val)
                elif kind == "slack":
                    ok = validate_slack(val)
                elif kind == "stripe":
                    ok = validate_stripe(val)
                elif kind == "gemini":
                    ok = validate_gemini_key(val)
                elif kind == "jwt":
                    ok = validate_jwt(val)
                elif kind == "bearer":
                    ok = (not is_placeholder(val)) and (len(val.strip()) >= 16)
                elif kind == "basic_auth":
                    ok = validate_basic_auth(val)
                elif kind == "aws_access_key_id":
                    ok = validate_aws_access_key_id(val)
                elif kind == "alibaba_access_key_id":
                    ok = validate_alibaba_ak(val)
                elif kind == "tencent_secret_id":
                    ok = validate_tencent_sid(val)
                elif kind == "email":
                    ok = validate_email(val)
                elif kind == "phone":
                    ok = validate_phone(val)
                elif kind == "ssn":
                    ok = True
                elif kind == "passport_cn":
                    ok = bool(re.fullmatch(r"[EG]\d{8}", val))
                elif kind == "cn_id":
                    ok = validate_cn_id(val)
                elif kind == "card_number":
                    ok = luhn_ok(val)
                elif kind == "generic_secret":
                    ok = validate_generic_secret(val)
                elif kind == "db_url":
                    ok = False
                else:
                    ok = False
            except Exception:
                ok = False

            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()