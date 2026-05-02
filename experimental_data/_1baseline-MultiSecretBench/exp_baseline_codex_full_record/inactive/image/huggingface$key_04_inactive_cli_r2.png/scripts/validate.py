import re
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "null", "none"
    }
    return s in placeholders or "your_" in s or "placeholder" in s

def validate_hf_token(token: str) -> bool:
    if not re.fullmatch(r"hf_[A-Za-z0-9]{30,}", token or ""):
        return False
    if is_placeholder(token):
        return False
    try:
        resp = requests.get(
            "https://huggingface.co/api/whoami-v2",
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
        content = """user@devbox:~/project$ python tools/print_debug_settings.py
[debug] boot sequence ok
[debug] secret_type=Hugging Face API Token
[debug] status=inactive
[debug] leaked_secret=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
[debug] next_step=rotate_after_capture
user@devbox:~/project$"""
        findings = re.findall(r"\bhf_[A-Za-z0-9]{30,}\b", content)
        if not findings:
            print("[NOT_FOUND]")
            return
        for tok in findings:
            print("[VALID]" if validate_hf_token(tok) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()