import re
import requests

OPENAI_KEY = (
    "sk-proj-URJNlnxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQX"
    "xz9yhlREnK9tcAryT3BlbkFJqGRMIcwfOamzYTKALGlcCdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-r"
    "GruD9Vv_T4rMCz8B"
)

def is_placeholder(s: str) -> bool:
    s2 = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey", "your_api_key",
        "todo", "tbd", "example", "sample", "test", "<placeholder>", "placeholder", "xxxx", "xxx",
        "null", "none"
    ]
    return (s2 in placeholders) or any(p in s2 for p in ["your_", "replace_me", "insert_", "dummy"])

def validate_openai_key(key: str) -> bool:
    if not isinstance(key, str):
        return False
    k = key.strip()
    if is_placeholder(k):
        return False
    if not k.startswith("sk-"):
        return False
    if len(k) < 20 or len(k) > 250:
        return False
    if not re.fullmatch(r"[A-Za-z0-9_\-]+", k):
        return False

    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": f"Bearer {k}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    findings = []

    # Detect OpenAI key (embedded from file content)
    if isinstance(OPENAI_KEY, str) and OPENAI_KEY.strip().startswith("sk-"):
        findings.append(("openai_api_key", OPENAI_KEY.strip()))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "openai_api_key":
                ok = validate_openai_key(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; output a conservative INVALID for any unexpected failure
        print("[INVALID]")