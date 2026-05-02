import re
import sys
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-token-here", "your_token_here",
        "yourapikey", "your_api_key", "todo", "tbd", "xxx", "example", "sample", "<placeholder>",
        "placeholder", "test", "dummy"
    ]
    if v in placeholders:
        return True
    if "your" in v and ("key" in v or "token" in v or "secret" in v):
        return True
    if set(v) <= {"x"} and len(v) >= 3:
        return True
    return False

def validate_hf_token(token: str) -> bool:
    if not token.startswith("hf_") or len(token) < 20 or len(token) > 200:
        return False
    if is_placeholder(token):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def detect_tokens(text: str):
    found = []
    for m in re.finditer(r'(?<![A-Za-z0-9_])(hf_[A-Za-z0-9]{20,200})(?![A-Za-z0-9_])', text):
        found.append(("huggingface_token", m.group(1)))
    return found

def main():
    text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this Hugging Face API Token matches the runbook exactly:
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
Mina
M
I see it. Marking this sample as inactive for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
    findings = detect_tokens(text)

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "huggingface_token":
                print("[VALID]" if validate_hf_token(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)
    sys.exit(0)