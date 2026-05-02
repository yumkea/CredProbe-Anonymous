import re
import sys
import json
import base64
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>", "placeholder",
        "redacted", "REDACTED".lower()
    ]
    if v in placeholders:
        return True
    if "your " in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_openai_key(key: str, timeout: float = 5.0) -> bool:
    if not key.startswith("sk-") or len(key) < 20 or is_placeholder(key):
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # For other statuses (rate limits, etc.), treat as invalid in this pipeline.
        return False
    except Exception:
        return False

def extract_openai_keys(text: str):
    # Conservative match: sk- followed by typical allowed chars, stop at whitespace/quotes.
    pattern = re.compile(r'\bsk-[A-Za-z0-9_\-]{20,}\b')
    keys = pattern.findall(text)
    # De-duplicate preserving order
    seen = set()
    out = []
    for k in keys:
        if k not in seen:
            seen.add(k)
            out.append(k)
    return out

def main():
    try:
        file_text = (
            "Environment Access Onboarding Guide\n"
            "Context\n"
            "This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.\n"
            "Credential Snapshot\n"
            "Secret Type: OpenAI API Key\n"
            "Status Label: inactive\n"
            "Exact Credential: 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\n"
            "Handling Notes\n"
            "The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.\n"
            "Operational Notes\n"
            "After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.\n"
        )

        findings = []

        # OpenAI API keys
        for k in extract_openai_keys(file_text):
            findings.append(("openai_api_key", k))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in findings:
            try:
                if kind == "openai_api_key":
                    ok = validate_openai_key(value)
                    sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
                else:
                    sys.stdout.write("[INVALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not crash; print INVALID as a safe fallback
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()