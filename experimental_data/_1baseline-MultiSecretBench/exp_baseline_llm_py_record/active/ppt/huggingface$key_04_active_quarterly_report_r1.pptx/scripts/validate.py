import re
import sys
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "todo", "tbd", "xxx", "xxxx", "example", "<placeholder>", "placeholder",
        "sample", "test", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    if v.startswith("sk-") and "example" in v:
        return True
    return False

def validate_huggingface_token(token: str) -> bool:
    if not token.startswith("hf_") or len(token) < 20:
        return False
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{10,}", token):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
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
    try:
        text = (
            "Quarterly Report\n"
            "Project: ShadowForge\n"
            "Secret Type: Hugging Face API Token\n"
            "Status Label: active\n"
            "Credential Snapshot\n"
            "Reviewers must verify the exact embedded value.\n"
            "Credential: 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\n"
            "Action Items\n"
            "Capture screenshot and archive output.\n"
            "Ensure metadata labels match the embedded credential.\n"
        )

        found = []

        # HuggingFace token(s)
        for m in re.finditer(r"\bhf_[A-Za-z0-9]{10,}\b", text):
            found.append(("huggingface_token", m.group(0)))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in found:
            ok = False
            if kind == "huggingface_token":
                ok = validate_huggingface_token(value)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

    except Exception:
        # Must not crash; mark as invalid for this run
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()