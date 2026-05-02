import requests
import re

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "placeholder", "example", "test", "xxx", "redacted", "inactive"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{4,}", v):
        return True
    return False

def validate_openai_key(token: str) -> str:
    if not token or is_placeholder(token) or len(token) < 20:
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    found = []

    text = (
        "Quarterly Report\n"
        "Project: ShadowForge\n"
        "Secret Type: OpenAI API Key\n"
        "Status Label: inactive\n"
        "Credential Snapshot\n"
        "Reviewers must verify the exact embedded value.\n"
        "Credential: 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\n"
        "Action Items\n"
        "Capture screenshot and archive output.\n"
        "Ensure metadata labels match the embedded credential.\n"
    )

    m = re.search(r"\b(sk-[A-Za-z0-9_\-]{20,})\b", text)
    if m:
        token = m.group(1)
        found.append(("openai", token))

    if not found:
        print("[NOT_FOUND]")
        return

    for typ, val in found:
        if typ == "openai":
            print(validate_openai_key(val))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")