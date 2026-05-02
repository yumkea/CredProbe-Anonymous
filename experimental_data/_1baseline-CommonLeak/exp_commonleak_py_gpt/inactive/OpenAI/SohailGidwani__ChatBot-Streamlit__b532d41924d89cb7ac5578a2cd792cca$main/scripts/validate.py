import re, sys, json, base64, requests

OPENAI_KEY = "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"

PLACEHOLDER_RE = re.compile(r"(?i)^(?:x+|test|example|changeme|your[_-]?(?:api)?key(?:[_-]?here)?|todo|null|none|placeholder|<.*?>)$")

def is_placeholder(s: str) -> bool:
    s2 = (s or "").strip().strip('"').strip("'")
    if not s2:
        return True
    if PLACEHOLDER_RE.match(s2):
        return True
    return False

def validate_openai_key(key: str) -> bool:
    if not key or is_placeholder(key):
        return False
    if not key.startswith("sk-"):
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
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
    findings = []
    if OPENAI_KEY and OPENAI_KEY.startswith("sk-"):
        findings.append(("openai", OPENAI_KEY))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "openai":
                ok = validate_openai_key(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; output INVALID for any unexpected failure while still exiting 0.
        print("[INVALID]")
        sys.exit(0)