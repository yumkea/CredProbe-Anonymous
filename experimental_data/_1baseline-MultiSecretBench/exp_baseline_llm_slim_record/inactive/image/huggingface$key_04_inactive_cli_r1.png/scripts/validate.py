import re
import sys
import base64
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "example", "<placeholder>", "placeholder", "test",
        "sample", "null", "none", "inactive"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_hf_token(token: str) -> bool:
    if not token.startswith("hf_") or len(token) < 20:
        return False
    if is_placeholder(token):
        return False
    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {token}"}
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
    try:
        content = (
            "user@devbox:~/project$ python tools/print_debug_settings.py\n"
            "[debug] boot sequence ok\n"
            "[debug] secret_type=Hugging Face API Token\n"
            "[debug] status=inactive\n"
            "[debug] leaked_secret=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\n"
            "[debug] next_step=rotate_after_capture\n"
            "user@devbox:~/project$\n"
        )

        findings = []

        m = re.search(r"\bleaked_secret=(hf_[A-Za-z0-9]{10,})\b", content)
        if m:
            findings.append(("huggingface_token", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            try:
                if kind == "huggingface_token":
                    ok = validate_hf_token(value)
                    print("[VALID]" if ok else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()