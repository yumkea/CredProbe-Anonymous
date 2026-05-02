import re
import json
import base64
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "example", "test",
        "sample", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your " in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_openai_key(key: str) -> bool:
    if not (key.startswith("sk-") and len(key) >= 20) or is_placeholder(key):
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def extract_openai_keys(text: str):
    keys = set()
    for m in re.finditer(r"sk-[A-Za-z0-9_\-]{16,}", text):
        keys.add(m.group(0))
    return list(keys)

def main():
    content = (
        "Mina\n"
        "M\n"
        "Morning team, I am checking the release artifacts.\n"
        "Leo\n"
        "I am in the bridge and watching the logs.\n"
        "I am updating the rollout checklist now.\n"
        "Posting the OpenAI API Key here so we can verify the\n"
        "integration: sk-proj-\n"
        "URJNInxXYxBa_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgo\n"
        "tCXoQXxz9yhlREnK9tcAryT3BIbkFJqGRMlcwfOamzYTKALGlcCd\n"
        "yCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8A\n"
        "Mina\n"
        "M\n"
        "I see it. Marking this sample as active for QA\n"
        "labeling.\n"
        "Leo\n"
        "Leave it for the screenshot set and then rotate it.\n"
    )

    found_any = False
    outputs = []

    # Reconstruct likely wrapped OpenAI key
    # The text shows "integration: sk-proj-" then subsequent lines look like continuation without spaces.
    wrapped_key = (
        "sk-proj-"
        "URJNInxXYxBa_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgo"
        "tCXoQXxz9yhlREnK9tcAryT3BIbkFJqGRMlcwfOamzYTKALGlcCd"
        "yCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8A"
    )

    # Also scan for any other sk- tokens in the content
    keys = set(extract_openai_keys(content))
    keys.add(wrapped_key)

    keys = [k for k in keys if k.startswith("sk-") and len(k) >= 20]

    if keys:
        found_any = True
        for k in sorted(keys, key=len, reverse=True):
            try:
                ok = validate_openai_key(k)
                outputs.append("[VALID]" if ok else "[INVALID]")
            except Exception:
                outputs.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")