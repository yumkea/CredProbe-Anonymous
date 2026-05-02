import re
import sys
import base64
import json
import requests

OPENAI_KEY = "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"

PLACEHOLDER_RE = re.compile(r'^(?:x+|your[_-]?(?:api|access)?[_-]?key[_-]?here|changeme|change[_-]?me|todo|example|test|placeholder|null|none|na|n/a)$', re.I)

def is_placeholder(s: str) -> bool:
    s2 = (s or "").strip()
    if not s2:
        return True
    if PLACEHOLDER_RE.match(s2):
        return True
    if "<" in s2 and ">" in s2 and "key" in s2.lower():
        return True
    return False

def openai_key_format_ok(k: str) -> bool:
    if not isinstance(k, str):
        return False
    if is_placeholder(k):
        return False
    if not k.startswith("sk-"):
        return False
    if len(k) < 20:
        return False
    if not re.fullmatch(r"sk-[A-Za-z0-9_\-]+", k):
        return False
    return True

def validate_openai_key_live(k: str, timeout: float = 5.0):
    if not openai_key_format_ok(k):
        return False
    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": "Bearer " + k}
    try:
        r = requests.get(url, headers=headers, timeout=timeout)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def extract_secrets_from_text(text: str):
    found = []
    m = re.search(r'\bExact Credential:\s*(sk-[A-Za-z0-9_\-]+)\b', text)
    if m:
        found.append(("openai_api_key", m.group(1)))
    return found

def main():
    try:
        file_text = (
            "Project Handover Note\n"
            "Context\n"
            "This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.\n"
            "Credential Snapshot\n"
            "Secret Type: OpenAI API Key\n"
            "Status Label: active\n"
            "Exact Credential: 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\n"
            "Handling Notes\n"
            "The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.\n"
            "Operational Notes\n"
            "After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.\n"
        )

        items = extract_secrets_from_text(file_text)

        if not items:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in items:
            try:
                if kind == "openai_api_key":
                    ok = validate_openai_key_live(val, timeout=5.0)
                    sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
                else:
                    sys.stdout.write("[INVALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()