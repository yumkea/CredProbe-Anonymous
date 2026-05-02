import re
import base64
import json
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "dummy", "sample", "replace_me", "replace-me"
    ]
    if not v:
        return True
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= len(p) + 6:
            return True
    return False

def validate_openai_key(key: str) -> str:
    if is_placeholder(key):
        return "[INVALID]"
    if not re.fullmatch(r"sk-[A-Za-z0-9_\-]{20,}", key):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    text = (
        "user@devbox:~/project$ python tools/print_debug_settings.py\n"
        "[debug] boot sequence ok\n"
        "[debug] secret_type=OpenAI API Key\n"
        "[debug] status=active\n"
        "[debug] leaked_secret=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\n"
        "[debug] next_step=rotate_after_capture\n"
        "user@devbox:~/project$\n"
    )

    findings = []

    m = re.search(r"leaked_secret=(sk-[A-Za-z0-9_\-]{20,})", text)
    if m:
        findings.append(("openai_key", m.group(1)))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        if kind == "openai_key":
            print(validate_openai_key(value))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")