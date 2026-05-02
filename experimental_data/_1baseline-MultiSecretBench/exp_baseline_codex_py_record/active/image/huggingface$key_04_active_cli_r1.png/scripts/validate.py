import re
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "example", "test", "sample", "dummy", "null", "none"
    }
    return s in placeholders or s.startswith("your_") or "placeholder" in s

def validate_huggingface_token(token: str) -> str:
    if is_placeholder(token):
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
    results = []

    file_text = """user@devbox:~/project$p
python tools/print_debug_settings.py
[debug] boot sequence ok
[debug] secret_type=Hugging Face API Token
[debug] status=active
[debug] leaked_secret=hf_XmddEJlsqtyYKqqoyTjOdEizR0g0ABRzgi
[debug] next_step=rotate_after_capture
user@devbox:~/project$"""

    m = re.search(r"leaked_secret=(hf_[A-Za-z0-9]+)", file_text)
    if m:
        token = m.group(1)
        results.append(validate_huggingface_token(token))

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")