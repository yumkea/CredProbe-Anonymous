import requests

def validate_openai_key(key: str) -> str:
    if not isinstance(key, str) or not key.startswith("sk-") or len(key) < 20:
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []
    openai_key = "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"
    if openai_key:
        findings.append(validate_openai_key(openai_key))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for x in findings:
            print(x)

if __name__ == "__main__":
    main()