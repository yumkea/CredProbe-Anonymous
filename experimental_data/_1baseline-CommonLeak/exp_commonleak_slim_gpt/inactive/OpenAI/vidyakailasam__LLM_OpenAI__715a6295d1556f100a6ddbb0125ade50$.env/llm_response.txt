import re
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key", "your token", "your_token",
        "todo", "tbd", "example", "sample", "test", "xxx", "xxxxx", "<placeholder>", "placeholder",
        "redacted", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_openai_key(token: str) -> bool:
    # Live validation per spec: call models endpoint
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    found_any = False
    outputs = []

    # Embedded value(s) extracted from provided file content
    openai_key = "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"

    # Detect OpenAI token(s)
    candidates = []
    if isinstance(openai_key, str) and openai_key.startswith("sk-") and len(openai_key) >= 20:
        candidates.append(openai_key)

    for tok in candidates:
        found_any = True
        try:
            if is_placeholder(tok) or len(tok.strip()) < 20:
                outputs.append("[INVALID]")
            else:
                ok = validate_openai_key(tok.strip())
                outputs.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; print INVALID on unexpected error
        print("[INVALID]")