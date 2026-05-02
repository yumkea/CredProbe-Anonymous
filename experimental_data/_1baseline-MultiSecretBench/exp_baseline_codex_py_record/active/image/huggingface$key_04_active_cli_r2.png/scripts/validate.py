import re
import requests

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "changeme", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "example", "test", "dummy", "null", "none"
    }
    return s in placeholders or s.startswith("your_")

def validate_hf_token(token: str) -> str:
    if not token or is_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token):
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        content = """user@devbox:~/project$p
python tools/print_debug_settings.py
[debug] boot sequence ok
[debug] secret_type=Hugging Face API Token
[debug] status=active
[debug] leaked_secret=hf_XmddEJlsqtyYKqqoyTjOdEizR0g0ABRzgi
[debug] next_step=rotate_after_capture
user@devbox:~/project$"""
        findings = []
        for m in re.finditer(r"\bhf_[A-Za-z0-9]{20,}\b", content):
            findings.append(("hf_token", m.group(0)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if ftype == "hf_token":
                print(validate_hf_token(value))
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()