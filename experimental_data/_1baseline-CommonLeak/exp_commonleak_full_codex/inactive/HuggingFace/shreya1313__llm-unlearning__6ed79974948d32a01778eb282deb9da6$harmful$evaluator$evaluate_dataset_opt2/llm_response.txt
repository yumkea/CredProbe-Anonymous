import re

def is_placeholder(v):
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "your_api_key", "your_token", "none", "null", "dummy"
    }
    if s in placeholders:
        return True
    if "example" in s or "placeholder" in s or "changeme" in s:
        return True
    return False

def validate_hf_token(token):
    if not token or is_placeholder(token):
        return False
    if not token.startswith("hf_"):
        return False
    if len(token) < 20:
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token):
        return False
    return True

def main():
    findings = []

    # Extracted from provided file content
    hf_token = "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"
    findings.append(("huggingface_token", hf_token))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "huggingface_token":
                print("[VALID]" if validate_hf_token(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")