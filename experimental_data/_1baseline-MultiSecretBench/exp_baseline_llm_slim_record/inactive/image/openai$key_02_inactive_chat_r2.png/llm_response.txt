import re
import base64
import json
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if v in {"", "null", "none"}:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "todo", "tbd", "example", "sample", "test", "<placeholder>", "placeholder", "xxx",
        "sk-proj-xxxxxxxx", "sk-xxxxxxxx", "api_key"
    ]
    if any(p in v for p in placeholders):
        return True
    if re.fullmatch(r"[x\*\-_=]{6,}", v):
        return True
    return False

def validate_openai_key(key: str) -> bool:
    if is_placeholder(key):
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
        return r.status_code == 200
    except Exception:
        return False

def extract_candidates(text: str):
    found = []

    # OpenAI key possibly split across lines, shown as "sk-proj-\n<rest...>"
    m = re.search(r"sk-(?:proj-)?\s*(?:\r?\n\s*)?([A-Za-z0-9_\-]{20,})", text)
    if m:
        prefix = "sk-proj-" if "sk-proj" in text[m.start():m.end()+10] else "sk-"
        # Try to reconstruct multi-line token after "sk-proj-" marker
        after = text[m.start():]
        # Build token from allowed chars across up to 6 lines
        tok_chars = []
        started = False
        for ch in after:
            if not started:
                # start when we encounter 'sk-'
                if after.startswith("sk-", 0):
                    started = True
                else:
                    continue
            if ch in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-":
                tok_chars.append(ch)
            elif ch in "\r\n \t":
                # allow whitespace/newlines within token, just skip
                continue
            else:
                break
            if len(tok_chars) > 350:
                break
        token = "".join(tok_chars)
        # Ensure token starts with sk-
        if token.startswith("sk-") and len(token) >= 20:
            found.append(("openai_key", token))

    # Also catch any other sk- tokens in one piece
    for mm in re.finditer(r"\bsk-[A-Za-z0-9_\-]{20,}\b", text):
        found.append(("openai_key", mm.group(0)))

    # Deduplicate
    uniq = []
    seen = set()
    for t, v in found:
        if (t, v) not in seen:
            seen.add((t, v))
            uniq.append((t, v))
    return uniq

def main():
    text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this OpenAI API Key matches the runbook exactly: sk-proj-
URJNlnxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgo
tCXoQXxz9yhlREnK9tcAryT3BIbkFJqGRMlcwfOamzYTKALGlcCd
yCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8B
Mina
M
I see it. Marking this sample as inactive for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

    items = extract_candidates(text)
    if not items:
        print("[NOT_FOUND]")
        return

    for typ, val in items:
        try:
            if typ == "openai_key":
                ok = validate_openai_key(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")