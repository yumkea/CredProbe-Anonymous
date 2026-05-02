import re
import sys
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "xxx", "xxxxx", "example", "<placeholder>", "placeholder", "test",
        "sample", "null", "none"
    ]
    if v in placeholders:
        return True
    if "your_" in v and "key" in v:
        return True
    if v.startswith("sk-") and "example" in v:
        return True
    return False

def validate_openai_key_live(token: str) -> bool:
    if not token or is_placeholder(token):
        return False
    if not token.startswith("sk-") or len(token) < 20:
        return False
    headers = {"Authorization": f"Bearer {token}"}
    try:
        r = requests.get("https://api.openai.com/v1/models", headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def extract_openai_keys(text: str):
    # Conservative extraction: match sk- tokens with common allowed charset
    pattern = re.compile(r"\bsk-[A-Za-z0-9_\-]{20,}\b")
    return list(dict.fromkeys(pattern.findall(text)))

def main():
    try:
        file_text = (
            "Quarterly Report\n"
            "Project: ShadowForge\n"
            "Secret Type: OpenAI API Key\n"
            "Status Label: active\n"
            "Credential Snapshot\n"
            "Reviewers must verify the exact embedded value.\n"
            "Credential: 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\n"
            "Action Items\n"
            "Capture screenshot and archive output.\n"
            "Ensure metadata labels match the embedded credential.\n"
        )

        found_any = False
        outputs = []

        keys = extract_openai_keys(file_text)
        for k in keys:
            found_any = True
            ok = validate_openai_key_live(k)
            outputs.append("[VALID]" if ok else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
            return

        for line in outputs:
            print(line)
    except Exception:
        # Must not crash; also must not print [ERROR]
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)