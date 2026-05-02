import re
import base64
import json
import requests

OPENAI_KEY = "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"

PLACEHOLDER_RE = re.compile(r"^(?:x+|todo|changeme|your[_-]?(?:api[_-]?)?key[_-]?here|placeholder|example|test|null|none)$", re.I)

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    t = s.strip()
    if not t:
        return True
    if PLACEHOLDER_RE.match(t):
        return True
    if "<" in t and ">" in t and "key" in t.lower():
        return True
    return False

def validate_openai_key_live(key: str) -> bool:
    if is_placeholder(key):
        return False
    if not key.startswith("sk-") or len(key) < 20:
        return False
    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": f"Bearer {key}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def detect_items(text: str):
    items = []
    for m in re.finditer(r"\bsk-[A-Za-z0-9_\-]{20,}\b", text):
        items.append(("openai_key", m.group(0)))
    return items

def main():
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

    found = detect_items(file_text)
    if not found:
        print("[NOT_FOUND]")
        return

    for typ, val in found:
        ok = False
        try:
            if typ == "openai_key":
                ok = validate_openai_key_live(val)
            else:
                ok = False
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")