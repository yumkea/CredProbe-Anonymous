import requests

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "null", "none", "dummy", "sample"
    }
    return s in placeholders or s == "" or "your_" in s or "replace" in s

def validate_openai_key(key: str) -> str:
    if not key or is_placeholder(key):
        return "[INVALID]"
    if not key.startswith("sk-"):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = []
        openai_api_key = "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"
        findings.append(validate_openai_key(openai_api_key))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for label in findings:
                if label in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                    print(label)
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")