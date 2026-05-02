import re
import sys

try:
    import requests
except Exception:
    requests = None


def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "xxx", "your_key_here", "changeme", "change_me", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "replace_me", "redacted", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False


def validate_openai_key_live(token: str) -> bool:
    if requests is None:
        return False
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


def validate_openai_key(token: str) -> str:
    t = token.strip()
    if not t.startswith("sk-"):
        return "[INVALID]"
    if is_placeholder(t) or len(t) < 20:
        return "[INVALID]"
    # OpenAI keys are generally URL-safe-ish; allow -, _, letters, digits
    if not re.fullmatch(r"sk-[A-Za-z0-9_\-]{10,}", t):
        return "[INVALID]"
    ok = validate_openai_key_live(t)
    return "[VALID]" if ok else "[INVALID]"


def main():
    # Extracted from the provided file content (hardcoded; no file I/O).
    candidates = [
        "sk-proi-",
        "sk-proj-",
        "sk-proj-URJNInxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQXxz9yhlREnK9tcAryT3BlbkFJqGRMlcwfOamzYTKALGlcCd",
        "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",
        "sk-proj-URJNInxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQXxz9yhlREnK9tCArYt3BlbkFJqGRMLcwfOamzYTKALGlcCdyCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8B",
        # Reconstructed split key in text block
        "sk-proj-URJNInxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQXxz9yhlIREnK9tcAryT3BlbkFJqGRMLcwfOamzYTKALGlcCdyCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8B",
    ]

    # Deduplicate while preserving order
    seen = set()
    secrets = []
    for c in candidates:
        v = c.strip()
        if v and v not in seen:
            seen.add(v)
            secrets.append(v)

    if not secrets:
        print("[NOT_FOUND]")
        return

    for s in secrets:
        try:
            print(validate_openai_key(s))
        except Exception:
            print("[INVALID]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID rather than raising.
        print("[INVALID]")
        sys.exit(0)