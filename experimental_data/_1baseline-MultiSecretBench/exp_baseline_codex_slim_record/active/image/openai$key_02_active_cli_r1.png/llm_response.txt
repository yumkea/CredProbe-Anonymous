import re
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "null", "none", "dummy"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_openai_key(token: str) -> str:
    if not token or is_placeholder(token):
        return "[INVALID]"
    if not re.match(r"^sk-[A-Za-z0-9_\-]{20,}$", token):
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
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

if __name__ == "__main__":
    try:
        content = """user@devbox:~/project$ python tools/print_debug_settings.py
[debug] boot sequence ok
[debug] secret_type=OpenAI API Key
[debug] status=active
[debug] leaked_secret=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
[debug] next_step=rotate_after_capture
user@devbox:~/project$"""
        findings = []

        m = re.search(r"leaked_secret=(sk-[A-Za-z0-9_\-]+)", content)
        if m:
            findings.append(("openai", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for typ, val in findings:
                if typ == "openai":
                    print(validate_openai_key(val))
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")