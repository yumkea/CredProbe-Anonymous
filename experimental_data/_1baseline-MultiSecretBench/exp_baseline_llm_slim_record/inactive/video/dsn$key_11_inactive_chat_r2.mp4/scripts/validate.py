import re
import sys
import json
import base64
from urllib.parse import urlparse

FILE_TEXT = r"""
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

Please confirm this Sentry DSN matches the runbook
```

```plaintext
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Sentry DSN matches the runbook
```

```
Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Sentry DSN matches the runbook
```

```
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this Sentry DSN matches the runbook exactly: https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455
```

```plaintext
L

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Sentry DSN matches the runbook exactly: https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455
```

```plaintext
I just pulled the deployment notes for this environment.

Please confirm this Sentry DSN matches the runbook exactly: https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455

I see it. Marking this sample as inactive for QA labeling.
```

```plaintext
Please confirm this Sentry DSN matches the runbook exactly: https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455

I see it. Marking this sample as inactive for QA labeling.
```

```
Please confirm this Sentry DSN matches the runbook exactly: https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
```

```plaintext
Please confirm this Sentry DSN matches the runbook exactly: https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
```
"""

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
    "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if "your_" in v or "your-" in v:
        return True
    if v.startswith("xxx") or v.endswith("xxx"):
        return True
    if v in {"null", "none", "nil"}:
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn.strip())
        if p.scheme not in ("http", "https"):
            return False
        if not p.username:
            return False
        key = p.username
        if not re.fullmatch(r"[0-9a-fA-F]{16,64}", key):
            return False
        host = p.hostname or ""
        if "sentry.io" not in host:
            return False
        if not re.match(r"^o\d+\.", host):
            return False
        if not p.path or p.path == "/":
            return False
        proj = p.path.strip("/").split("/")[0]
        if not re.fullmatch(r"\d{3,20}", proj):
            return False
        return True
    except Exception:
        return False

def detect_secrets_and_pii(text: str):
    found = []

    # Sentry DSN
    for m in re.finditer(r"https?://[^\s'\"<>]+@[^/\s'\"<>]+/\d{3,20}", text):
        found.append(("sentry_dsn", m.group(0)))

    # Emails
    for m in re.finditer(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b", text):
        found.append(("email", m.group(0)))

    # US SSN
    for m in re.finditer(r"\b(?!000|666|9\d\d)\d{3}-(?!00)\d{2}-(?!0000)\d{4}\b", text):
        found.append(("ssn", m.group(0)))

    # JWT
    for m in re.finditer(r"\beyJ[A-Za-z0-9_-]*\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\b", text):
        found.append(("jwt", m.group(0)))

    # API keys common prefixes
    prefixes = [
        r"\bsk-ant-[A-Za-z0-9_-]{10,}\b",
        r"\bsk-[A-Za-z0-9_-]{10,}\b",
        r"\bhf_[A-Za-z0-9]{10,}\b",
        r"\bAIza[0-9A-Za-z_-]{20,}\b",
        r"\bghp_[A-Za-z0-9]{20,}\b",
        r"\bgho_[A-Za-z0-9]{20,}\b",
        r"\bghs_[A-Za-z0-9]{20,}\b",
        r"\bgithub_pat_[A-Za-z0-9_]{20,}\b",
        r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b",
        r"\bsk_(live|test)_[A-Za-z0-9]{10,}\b",
        r"\bpk_(live|test)_[A-Za-z0-9]{10,}\b",
        r"\brk_(live|test)_[A-Za-z0-9]{10,}\b",
    ]
    for pat in prefixes:
        for m in re.finditer(pat, text):
            found.append(("api_token", m.group(0)))

    # AWS Access Key ID
    for m in re.finditer(r"\bAKIA[0-9A-Z]{16}\b", text):
        found.append(("aws_access_key_id", m.group(0)))

    # Alibaba Cloud
    for m in re.finditer(r"\bLTAI[0-9A-Za-z]{12,20}\b", text):
        found.append(("alibaba_access_key_id", m.group(0)))

    # Tencent SecretId
    for m in re.finditer(r"\bAKID[0-9A-Za-z]{13,40}\b", text):
        found.append(("tencent_secret_id", m.group(0)))

    # Basic Auth header
    for m in re.finditer(r"Authorization:\s*Basic\s+([A-Za-z0-9+/=]{8,})", text, flags=re.IGNORECASE):
        found.append(("basic_auth", m.group(1)))

    # Bearer header
    for m in re.finditer(r"Authorization:\s*Bearer\s+([A-Za-z0-9._-]{8,})", text, flags=re.IGNORECASE):
        found.append(("bearer_token", m.group(1)))

    # DB URLs
    for m in re.finditer(r"\b(postgres(?:ql)?|mysql(?:\+pymysql)?|mongodb(?:\+srv)?|redis(?:s)?|mssql|oracle|cassandra)://[^\s'\"<>]+", text, flags=re.IGNORECASE):
        found.append(("db_url", m.group(0)))

    # SSH keys
    if re.search(r"-----BEGIN (RSA|DSA|EC|OPENSSH) PRIVATE KEY-----", text):
        found.append(("ssh_private_key", "PEM_BLOCK"))
    for m in re.finditer(r"\b(ssh-rsa|ssh-ed25519|ecdsa-sha2-[A-Za-z0-9-]+)\s+([A-Za-z0-9+/=]{20,})", text):
        found.append(("ssh_public_key", m.group(0)))

    # Generic secret assignment (conservative)
    for m in re.finditer(r"(?i)\b(password|passwd|pwd|secret|token|api_key|apikey|auth|credential|passphrase|key)\b\s*[:=]\s*([\"'])(.{4,200}?)\2", text):
        val = m.group(3).strip()
        if val and not is_placeholder(val):
            found.append(("generic_secret", val))

    return found

def validate_item(kind: str, value: str) -> bool:
    if kind == "sentry_dsn":
        return validate_sentry_dsn(value)
    if kind == "email":
        return bool(re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", value))
    if kind == "ssn":
        return bool(re.fullmatch(r"(?!000|666|9\d\d)\d{3}-(?!00)\d{2}-(?!0000)\d{4}", value))
    if kind == "jwt":
        try:
            parts = value.split(".")
            if len(parts) != 3:
                return False
            def b64url_decode(s):
                s = s + "=" * ((4 - len(s) % 4) % 4)
                return base64.urlsafe_b64decode(s.encode("utf-8"))
            hdr = json.loads(b64url_decode(parts[0]).decode("utf-8", "strict"))
            pl = json.loads(b64url_decode(parts[1]).decode("utf-8", "strict"))
            return isinstance(hdr, dict) and isinstance(pl, dict)
        except Exception:
            return False
    if kind in ("api_token", "bearer_token", "basic_auth", "generic_secret"):
        return (not is_placeholder(value)) and (len(value.strip()) >= 8)
    if kind == "aws_access_key_id":
        return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", value))
    if kind == "alibaba_access_key_id":
        return bool(re.fullmatch(r"LTAI[0-9A-Za-z]{12,20}", value))
    if kind == "tencent_secret_id":
        return bool(re.fullmatch(r"AKID[0-9A-Za-z]{13,40}", value))
    if kind == "db_url":
        return True
    if kind == "ssh_private_key":
        return True
    if kind == "ssh_public_key":
        try:
            parts = value.split()
            if len(parts) < 2:
                return False
            base64.b64decode(parts[1] + "==", validate=True)
            return True
        except Exception:
            return False
    return False

def main():
    try:
        items = detect_secrets_and_pii(FILE_TEXT)
        if not items:
            print("[NOT_FOUND]")
            return

        # Deduplicate
        uniq = []
        seen = set()
        for k, v in items:
            key = (k, v)
            if key in seen:
                continue
            seen.add(key)
            uniq.append((k, v))

        for kind, val in uniq:
            try:
                ok = validate_item(kind, val)
                print("[VALID]" if ok else "[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        # Must not crash; if something goes wrong, safest is to output INVALID once.
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)