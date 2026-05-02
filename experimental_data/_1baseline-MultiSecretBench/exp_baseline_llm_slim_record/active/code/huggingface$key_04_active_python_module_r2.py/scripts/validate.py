import re
import requests

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-token-here", "your_token_here",
        "yourapikey", "your_api_key", "todo", "tbd", "xxx", "example", "sample", "<placeholder>",
        "placeholder", "test", "dummy"
    ]
    return v in placeholders or any(p in v for p in ["<", ">", "replace_me"])

def validate_huggingface_token(token: str, timeout: float = 5.0) -> bool:
    if not token or is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{16,200}", token):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    try:
        findings = []
        leaked_secret = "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"

        if re.search(r"\bhf_[A-Za-z0-9]{16,200}\b", leaked_secret):
            findings.append(("huggingface_token", leaked_secret))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, val in findings:
            if kind == "huggingface_token":
                ok = validate_huggingface_token(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()