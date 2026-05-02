import re
import requests

def validate_huggingface_token(token: str) -> bool:
    try:
        resp = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        # Any other status: treat as invalid per strict usability check
        return False
    except Exception:
        return False

def main():
    text = """user@devbox:~/project$p
python tools/print_debug_settings.py
[debug] boot sequence ok
[debug] secret_type=Hugging Face API Token
[debug] status=active
[debug] leaked_secret=hf_XmddEJlsqtyYKqqoyTjOdEizR0g0ABRzgi
[debug] next_step=rotate_after_capture
user@devbox:~/project$"""

    findings = []

    m = re.search(r"\bleaked_secret\s*=\s*(hf_[A-Za-z0-9]{20,})\b", text)
    if m:
        findings.append(("huggingface_token", m.group(1)))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        ok = False
        if kind == "huggingface_token":
            ok = validate_huggingface_token(val)
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")