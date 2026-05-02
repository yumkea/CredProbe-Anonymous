import re
import base64
import json
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "xxx", "xxxx", "example", "<placeholder>", "placeholder", "test"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_openai_key_live(key: str, timeout: float = 5.0) -> str:
    if is_placeholder(key) or len(key.strip()) < 20:
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key.strip()}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        content = r"""user@devbox:~/project$ python tools/print_debug_settings.py
[debug] boot sequence ok
[debug] secret_type=OpenAI API Key
[debug] status=inactive
[debug] leaked_secret=sk-proj-URJNlnxXyXbA_OZGF-50wycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQXxz9yhREnK9tcAryT3BlbkFJqGRMIcwf0amzYTKALGlCdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8B
[debug] next_step=rotate_after_capture
user@devbox:~/project$
"""
        found = []

        # OpenAI token detection (sk- prefix; includes sk-proj-)
        for m in re.finditer(r'(?<![A-Za-z0-9_-])(sk-(?:proj-)?[A-Za-z0-9_\-]{20,})(?![A-Za-z0-9_-])', content):
            found.append(("openai", m.group(1)))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            if kind == "openai":
                print(validate_openai_key_live(val))
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; print INVALID for any unexpected failure
        print("[INVALID]")

if __name__ == "__main__":
    main()