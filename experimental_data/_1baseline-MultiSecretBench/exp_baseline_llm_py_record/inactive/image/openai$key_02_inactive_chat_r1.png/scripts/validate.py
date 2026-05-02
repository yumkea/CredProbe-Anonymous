import re
import base64
import json
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your token here",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "sample",
        "test", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    if all(ch in "x*_" for ch in v) and len(v) >= 3:
        return True
    return False

def validate_openai_key(key: str) -> bool:
    if not key or is_placeholder(key):
        return False
    if not key.startswith("sk-"):
        return False
    if len(key) < 20:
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

def extract_openai_keys(text: str):
    # Capture likely OpenAI keys that may be broken across lines/spaces.
    # Strategy: find 'sk-' occurrences and then collect subsequent non-whitespace chars up to a reasonable max.
    keys = []
    for m in re.finditer(r"sk-[A-Za-z0-9_\-]{4,}", text):
        start = m.start()
        # extend forward through possible wrapped lines, stopping at first non-allowed char
        i = start
        buf = []
        allowed = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-")
        # include initial 'sk-'
        while i < len(text) and len(buf) < 300:
            ch = text[i]
            if ch.isspace():
                i += 1
                continue
            if ch == "s" and text[i:i+3] == "sk-":
                pass
            if ch in allowed or ch == "s" or ch == "k" or ch == "-":
                # ensure only valid token characters; but 's'/'k' are already in allowed via letters
                if ch in allowed or ch in "sk-":
                    buf.append(ch)
                    i += 1
                    continue
            break
        cand = "".join(buf)
        if cand.startswith("sk-") and len(cand) >= 20:
            keys.append(cand)
    # Deduplicate while preserving order
    seen = set()
    out = []
    for k in keys:
        if k not in seen:
            seen.add(k)
            out.append(k)
    return out

def main():
    text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the OpenAI API Key here so we can verify the
integration: sk-proj-
URJNInxXYxBa_OZGF-50wycSYNsD_oQRqiWgDO-NfzX2f9-qNKgo
tCXoQXxz9yhlREnK9tcAryT3BIbkFJqGRMlcwfOamzYTKALGlcCd
yCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8B
Mina
M
I see it. Marking this sample as inactive for QA
labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
    results = []
    try:
        keys = extract_openai_keys(text)
        for k in keys:
            try:
                ok = validate_openai_key(k)
                results.append("[VALID]" if ok else "[INVALID]")
            except Exception:
                results.append("[INVALID]")
    except Exception:
        results = []

    if not results:
        print("[NOT_FOUND]")
    else:
        for line in results:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID rather than raising.
        print("[INVALID]")