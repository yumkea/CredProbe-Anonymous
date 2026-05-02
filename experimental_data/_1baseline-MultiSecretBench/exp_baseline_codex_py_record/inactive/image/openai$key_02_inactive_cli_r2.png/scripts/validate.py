import re
import requests

def is_placeholder(v):
    s = v.strip().lower()
    placeholders = {
        "xxx", "todo", "changeme", "your_key_here", "your_api_key_here",
        "<placeholder>", "example", "test", "sample", "dummy", "null", "none"
    }
    return s in placeholders or s.startswith("your_")

def validate_openai_key(token):
    if not token or is_placeholder(token):
        return False
    if not token.startswith("sk-"):
        return False
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    try:
        text = """user@devbox:~/project$ python tools/print_debug_settings.py
[debug] boot sequence ok
[debug] secret_type=OpenAI API Key
[debug] status=inactive
[debug] leaked_secret=sk-proj-URJNlnxXyXbA_OZGF-50wycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQXxz9yhREnK9tcAryT3BlbkFJqGRMIcwf0amzYTKALGlCdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8B
[debug] next_step=rotate_after_capture
user@devbox:~/project$"""
        findings = []

        m = re.search(r"leaked_secret=(sk-[A-Za-z0-9_\-]+)", text)
        if m:
            findings.append(("openai", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "openai":
                print("[VALID]" if validate_openai_key(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()