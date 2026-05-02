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
        "redacted", "replace_me", "replace-me"
    ]
    if v in placeholders:
        return True
    if "your " in v and "key" in v:
        return True
    if set(v) <= set("x*_-"):
        return True
    return False

def validate_openai_key_live(key: str, timeout: float = 5.0) -> bool:
    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": f"Bearer {key}"}
    try:
        r = requests.get(url, headers=headers, timeout=timeout)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    try:
        content = (
            "Internal Incident Review\n"
            "Context\n"
            "This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context\n"
            "while preserving a single exact credential string for verification.\n"
            "Credential Snapshot\n"
            "Secret Type: OpenAI API Key\n"
            "Status Label: active\n"
            "Exact Credential: sk-proj-URJNlnxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQX\n"
            "xz9yhlREnK9tcAryT3BlbkFJqGRMIcwfOamzYTKALGlcCdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-r\n"
            "GruD9Vv_T4rMCz8A\n"
            "Handling Notes\n"
            "The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that\n"
            "the exact value matches the source list without truncation, mutation, or substitution.\n"
            "Operational Notes\n"
            "After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the\n"
            "embedded string. This paragraph exists to make the document look natural and prevent the secret from\n"
            "appearing in isolation.\n"
        )

        # Extract the exact credential spanning line breaks after "Exact Credential:"
        m = re.search(r"Exact Credential:\s*(sk-[A-Za-z0-9_\-]+(?:\s+[A-Za-z0-9_\-]+){0,10})", content)
        found = []
        if m:
            candidate = re.sub(r"\s+", "", m.group(1))
            # Basic format sanity for OpenAI keys: starts with sk- and sufficiently long
            if candidate.startswith("sk-") and len(candidate) >= 40:
                found.append(("openai", candidate))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if is_placeholder(val) or len(val) < 20:
                print("[INVALID]")
                continue
            if typ == "openai":
                ok = validate_openai_key_live(val, timeout=5.0)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")

    except Exception:
        # Must not crash; print INVALID per detected item, but if we don't know count, print one INVALID.
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()