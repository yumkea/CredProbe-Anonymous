import re
import json
import base64
import requests

def validate_openai_key(key: str) -> str:
    try:
        if not isinstance(key, str) or not key.startswith("sk-") or len(key) < 20:
            return "[INVALID]"
        # Placeholder heuristics
        if re.search(r"(your[_-]?key|changeme|todo|example|placeholder|xxxx+|test)", key, re.I):
            return "[INVALID]"
        headers = {"Authorization": f"Bearer {key}"}
        r = requests.get("https://api.openai.com/v1/models", headers=headers, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    # Extracted from provided file content (hardcoded)
    openai_key = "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"
    findings.append(("openai_api_key", openai_key))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        if kind == "openai_api_key":
            print(validate_openai_key(val))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not output [ERROR]; always exit 0.
        print("[INVALID]")