import re
import base64
import json
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "xxx", "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "<placeholder>", "placeholder", "example", "sample", "test", "dummy"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_key", "your key", "replace_me", "replace me", "enter your", "insert your"]):
        return True
    return False

def validate_openai_key(key: str) -> bool:
    try:
        if not key.startswith("sk-") or len(key.strip()) < 20 or is_placeholder(key):
            return False
        headers = {"Authorization": f"Bearer {key}"}
        r = requests.get("https://api.openai.com/v1/models", headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    findings = []

    file_text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the OpenAI API Key here so we can verify the
integration: sk-proj-
URJNInxXYxBa_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgo
tCXoQXxz9yhlREnK9tcAryT3BIbkFJqGRMlcwfOamzYTKALGlcCd
yCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8A
Mina
M
I see it. Marking this sample as active for QA
labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

    # Extract OpenAI key possibly split across lines after "sk-"
    m = re.search(r"(sk-(?:proj-)?)([A-Za-z0-9_\-]{10,}(?:\s+[A-Za-z0-9_\-]{10,}){0,20})", file_text)
    if m:
        prefix = m.group(1)
        rest = re.sub(r"\s+", "", m.group(2))
        openai_key = prefix + rest
        findings.append(("openai_key", openai_key))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "openai_key":
                ok = validate_openai_key(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID for any unhandled error
        print("[INVALID]")