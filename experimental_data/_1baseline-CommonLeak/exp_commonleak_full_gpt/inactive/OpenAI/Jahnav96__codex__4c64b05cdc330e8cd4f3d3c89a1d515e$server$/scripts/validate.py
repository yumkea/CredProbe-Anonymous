import base64
import json
import re
import sys
import requests

TIMEOUT = 5

FILE_TEXT = 'OPENAI_API_KEY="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"\n'

PLACEHOLDER_RE = re.compile(
    r"(your[_-]?|change(me)?|todo|tbd|example|sample|test|dummy|placeholder|xxxx+|^x+$|^na$|^n/a$)",
    re.IGNORECASE,
)

def is_placeholder(s: str) -> bool:
    s2 = s.strip().strip('"').strip("'").strip()
    if not s2:
        return True
    if PLACEHOLDER_RE.search(s2):
        return True
    return False

def validate_openai_key(key: str) -> bool:
    k = key.strip()
    if is_placeholder(k):
        return False
    # Basic format sanity: OpenAI keys commonly start with "sk-" (including sk-proj-*)
    if not k.startswith("sk-"):
        return False
    if len(k) < 20:
        return False
    # Live validation
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {k}"},
            timeout=TIMEOUT,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Other statuses treated as invalid for strictness
        return False
    except Exception:
        return False

def extract_openai_keys(text: str):
    keys = []
    # Capture value in quotes after OPENAI_API_KEY=
    m = re.findall(r'OPENAI_API_KEY\s*=\s*["\']([^"\']+)["\']', text)
    for v in m:
        if v and v not in keys:
            keys.append(v)
    # Fallback: any sk- token that looks like OpenAI (avoid generic short ones)
    for v in re.findall(r'\bsk-[A-Za-z0-9_\-]{20,}\b', text):
        if v not in keys:
            keys.append(v)
    return keys

def main():
    try:
        found_any = False
        outputs = []

        openai_keys = extract_openai_keys(FILE_TEXT)
        for k in openai_keys:
            found_any = True
            outputs.append("[VALID]" if validate_openai_key(k) else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)
    except Exception:
        # Must not crash; produce deterministic output
        print("[INVALID]")

if __name__ == "__main__":
    main()