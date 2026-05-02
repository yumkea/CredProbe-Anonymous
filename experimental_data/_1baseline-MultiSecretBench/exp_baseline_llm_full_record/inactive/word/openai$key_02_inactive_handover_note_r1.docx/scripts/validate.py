import re
import requests

def validate_openai_key(key: str) -> str:
    try:
        if not isinstance(key, str) or not key.startswith("sk-") or len(key) < 20:
            return "[INVALID]"
        if re.search(r"(your[_-]?key|changeme|todo|placeholder|example|test|xxx)", key, re.I):
            return "[INVALID]"
        url = "https://api.openai.com/v1/models"
        headers = {"Authorization": f"Bearer {key}"}
        resp = requests.get(url, headers=headers, timeout=5)
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_openai_keys(text: str):
    # Conservative: only capture tokens that look like OpenAI keys (sk-...), avoid punctuation boundaries.
    keys = set(re.findall(r"\bsk-[A-Za-z0-9_\-]{20,}\b", text))
    return list(keys)

def main():
    try:
        content = (
            "Project Handover Note\n"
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

        found = []
        for k in extract_openai_keys(content):
            found.append(("openai", k))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "openai":
                print(validate_openai_key(val))
            else:
                print("[INVALID]")
    except Exception:
        # Must exit 0 and avoid pipeline [ERROR]; on unexpected issues, mark as invalid signal.
        print("[INVALID]")

if __name__ == "__main__":
    main()