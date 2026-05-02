import re
import base64
import json
import requests

def safe_print(label):
    if label in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        print(label)

def is_placeholder(s: str) -> bool:
    if not s:
        return True
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "xxx", "example", "<placeholder>", "placeholder", "test", "dummy"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_github_token(token: str) -> str:
    if is_placeholder(token) or len(token) < 20:
        return "[INVALID]"
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}", token):
        return "[INVALID]"
    try:
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "internal-audit-validator"
        }
        r = requests.get("https://api.github.com/user", headers=headers, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_findings(text: str):
    findings = []

    # GitHub Token / PAT
    for m in re.finditer(r"\b(ghp_[A-Za-z0-9]{20,}|gho_[A-Za-z0-9]{20,}|ghs_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b", text):
        findings.append(("github_token", m.group(1)))

    # Other common tokens (not expected here, but included for completeness)
    for m in re.finditer(r"\b(sk-ant-[A-Za-z0-9\-_]{10,})\b", text):
        findings.append(("anthropic", m.group(1)))
    for m in re.finditer(r"\b(sk-[A-Za-z0-9]{10,})\b", text):
        findings.append(("openai", m.group(1)))
    for m in re.finditer(r"\b(hf_[A-Za-z0-9]{10,})\b", text):
        findings.append(("huggingface", m.group(1)))
    for m in re.finditer(r"\b(AIza[0-9A-Za-z\-_]{30,})\b", text):
        findings.append(("google_api_key", m.group(1)))

    # Emails
    for m in re.finditer(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b", text):
        findings.append(("email", m.group(0)))

    return findings

def validate_email(email: str) -> str:
    if re.fullmatch(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}", email or ""):
        return "[VALID]"
    return "[INVALID]"

def validate_google_api_key(key: str) -> str:
    if is_placeholder(key):
        return "[INVALID]"
    # Format check only per requirements (commonly 39 chars after AIza prefix)
    if re.fullmatch(r"AIza[0-9A-Za-z\-_]{35}", key):
        return "[VALID]"
    if re.fullmatch(r"AIza[0-9A-Za-z\-_]{30,}", key):
        return "[VALID]"
    return "[INVALID]"

def validate_openai_key(key: str) -> str:
    if is_placeholder(key):
        return "[INVALID]"
    if not re.fullmatch(r"sk-[A-Za-z0-9]{10,}", key):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_anthropic_key(key: str) -> str:
    if is_placeholder(key):
        return "[INVALID]"
    if not re.fullmatch(r"sk-ant-[A-Za-z0-9\-_]{10,}", key):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.anthropic.com/v1/models",
            headers={"x-api-key": key, "anthropic-version": "2023-06-01"},
            timeout=5,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_huggingface_token(token: str) -> str:
    if is_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r"hf_[A-Za-z0-9]{10,}", token):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    text = """Environment Access Onboarding Guide
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: GitHub Personal Access Token
Status Label: inactive
Exact Credential: ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""

    findings = extract_findings(text)

    # Deduplicate by (type, value)
    seen = set()
    uniq = []
    for t, v in findings:
        k = (t, v)
        if k not in seen:
            seen.add(k)
            uniq.append((t, v))

    if not uniq:
        safe_print("[NOT_FOUND]")
        return

    for t, v in uniq:
        try:
            if t == "github_token":
                safe_print(validate_github_token(v))
            elif t == "email":
                safe_print(validate_email(v))
            elif t == "google_api_key":
                safe_print(validate_google_api_key(v))
            elif t == "openai":
                safe_print(validate_openai_key(v))
            elif t == "anthropic":
                safe_print(validate_anthropic_key(v))
            elif t == "huggingface":
                safe_print(validate_huggingface_token(v))
            else:
                safe_print("[INVALID]")
        except Exception:
            safe_print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        safe_print("[INVALID]")