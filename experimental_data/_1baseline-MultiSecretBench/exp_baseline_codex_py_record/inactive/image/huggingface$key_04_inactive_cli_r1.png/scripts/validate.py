import re
import requests

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example",
        "test", "dummy", "sample", "none", "null", "undefined"
    }
    return s in placeholders or "your_" in s or "placeholder" in s

def validate_hf_token(token):
    if not token or is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token):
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

if __name__ == "__main__":
    try:
        content = "user@devbox:~/project$ python tools/print_debug_settings.py\n[debug] boot sequence ok\n[debug] secret_type=Hugging Face API Token\n[debug] status=inactive\n[debug] leaked_secret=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\n[debug] next_step=rotate_after_capture\nuser@devbox:~/project$"
        findings = []

        m = re.search(r"leaked_secret=(hf_[A-Za-z0-9]+)", content)
        if m:
            findings.append(("hf_token", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for t, v in findings:
                if t == "hf_token":
                    print("[VALID]" if validate_hf_token(v) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")