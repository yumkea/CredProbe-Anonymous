import re
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none"
    }
    return s in placeholders or "your_" in s or "placeholder" in s

def validate_openai_key(token: str) -> str:
    if not token or is_placeholder(token) or len(token) < 20:
        return "[INVALID]"
    if not token.startswith("sk-"):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_openai_keys(text: str):
    compact = re.sub(r"\s+", "", text)
    keys = set()
    for m in re.finditer(r"sk-[A-Za-z0-9_\-]{20,}", compact):
        keys.add(m.group(0))
    return list(keys)

if __name__ == "__main__":
    try:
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
Leave it for the screenshot set and then rotate it."""
        findings = []
        openai_keys = extract_openai_keys(file_text)
        for k in openai_keys:
            findings.append(validate_openai_key(k))
        if not findings:
            print("[NOT_FOUND]")
        else:
            for f in findings:
                print(f)
    except Exception:
        print("[INVALID]")