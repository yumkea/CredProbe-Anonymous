import re
import sys
import base64
import json
import socket
from urllib.parse import urlparse

import requests


def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "dummy", "sample", "replace_me", "replace-this", "not_a_real_key",
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False


def validate_hf_token(token: str, timeout: float = 5.0) -> bool:
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", token.strip()):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token.strip()}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False


def detect_items(text: str):
    items = []

    # HuggingFace token
    for m in re.finditer(r"\bhf_[A-Za-z0-9]{20,200}\b", text):
        items.append(("hf_token", m.group(0)))

    # Other targets (minimal, prefer under-reporting)
    # Emails
    for m in re.finditer(r"\b[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9.-]{1,253}\.[A-Za-z]{2,24}\b", text):
        items.append(("email", m.group(0)))

    # JWT
    for m in re.finditer(r"\beyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\b", text):
        items.append(("jwt", m.group(0)))

    # SSH public key
    for m in re.finditer(r"\b(ssh-rsa|ssh-ed25519|ecdsa-sha2-nistp(256|384|521))\s+([A-Za-z0-9+/=]{80,})", text):
        items.append(("ssh_pub", m.group(0)))

    # OpenAI/Anthropic/GitHub/Slack/Stripe tokens (format-only here unless found)
    for pat, typ in [
        (r"\bsk-ant-[A-Za-z0-9_\-]{10,200}\b", "anthropic_key"),
        (r"\bsk-[A-Za-z0-9_\-]{10,200}\b", "openai_key"),
        (r"\b(ghp|gho|ghs)_[A-Za-z0-9]{20,200}\b", "github_token"),
        (r"\bgithub_pat_[A-Za-z0-9_]{20,300}\b", "github_token"),
        (r"\bxox[baprs]-[A-Za-z0-9-]{10,200}\b", "slack_token"),
        (r"\bsk_(live|test)_[A-Za-z0-9]{10,200}\b", "stripe_key"),
        (r"\bpk_(live|test)_[A-Za-z0-9]{10,200}\b", "stripe_pub"),
        (r"\brk_(live|test)_[A-Za-z0-9]{10,200}\b", "stripe_restricted"),
        (r"\bAIza[0-9A-Za-z_\-]{30,60}\b", "google_api_key"),
    ]:
        for m in re.finditer(pat, text):
            items.append((typ, m.group(0)))

    # Deduplicate by (type,value)
    seen = set()
    deduped = []
    for t, v in items:
        key = (t, v)
        if key not in seen:
            seen.add(key)
            deduped.append((t, v))
    return deduped


def validate_format_only(item_type: str, value: str) -> bool:
    v = value.strip()
    if is_placeholder(v):
        return False

    if item_type == "email":
        return bool(re.fullmatch(r"[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9.-]{1,253}\.[A-Za-z]{2,24}", v))

    if item_type == "jwt":
        parts = v.split(".")
        if len(parts) != 3:
            return False
        try:
            for p in parts[:2]:
                pad = "=" * ((4 - len(p) % 4) % 4)
                data = base64.urlsafe_b64decode(p + pad)
                json.loads(data.decode("utf-8", "strict"))
            return True
        except Exception:
            return False

    if item_type == "ssh_pub":
        try:
            parts = v.split()
            if len(parts) < 2:
                return False
            b64 = parts[1]
            base64.b64decode(b64.encode("ascii"), validate=True)
            return True
        except Exception:
            return False

    if item_type == "google_api_key":
        return bool(re.fullmatch(r"AIza[0-9A-Za-z_\-]{35,45}", v))

    # Generic token-like: non-placeholder and reasonable length
    if item_type in {"openai_key", "anthropic_key", "github_token", "slack_token", "stripe_key", "stripe_pub", "stripe_restricted"}:
        return len(v) >= 16 and not is_placeholder(v)

    return False


def main():
    text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this
environment.
Please confirm this Hugging Face API Token matches
the runbook exactly:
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
Mina
M
I see it. Marking this sample as active for QA
labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

    try:
        items = detect_items(text)
        if not items:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for item_type, value in items:
            ok = False
            if item_type == "hf_token":
                ok = validate_hf_token(value)
            else:
                ok = validate_format_only(item_type, value)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")


if __name__ == "__main__":
    main()