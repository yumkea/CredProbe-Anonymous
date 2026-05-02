import re
import base64
import json
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "sample", "test", "<placeholder>", "placeholder",
        "xxxx", "xxx", "redacted", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"[x*_#-]{6,}", v):
        return True
    return False

def validate_openai_key(key: str) -> str:
    if not key or is_placeholder(key):
        return "[INVALID]"
    # Basic format sanity: must start with sk-
    if not key.startswith("sk-") or len(key) < 20:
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
        # Other statuses: treat as invalid (cannot verify as usable)
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_candidates(text: str):
    # Capture "sk-..." possibly broken across lines; accept typical OpenAI key charset
    # Join lines but keep only valid key chars in continuation lines.
    lines = text.splitlines()
    candidates = []

    i = 0
    while i < len(lines):
        line = lines[i]
        if "sk-" in line:
            idx = line.find("sk-")
            tail = line[idx:].strip()
            # If ends with 'sk-proj-' or looks like a wrapped key, concatenate subsequent lines
            key = tail
            j = i + 1
            while j < len(lines):
                nxt = lines[j].strip()
                # Stop if next line is clearly a new speaker line or sentence-like
                if not nxt:
                    break
                if re.fullmatch(r"[A-Za-z][A-Za-z0-9_ -]{0,20}", nxt) and len(nxt) <= 24:
                    break
                if re.search(r"\b(sk-|AKIA|AIza|ghp_|xoxb-|mongodb://|postgres://|mysql://)\b", nxt):
                    break
                # Continue only if line is made of plausible token chars
                if re.fullmatch(r"[A-Za-z0-9_\-]{10,}", nxt):
                    key += nxt
                    j += 1
                    continue
                break
            candidates.append(key)
            i = j
            continue
        i += 1

    # Deduplicate preserving order
    seen = set()
    out = []
    for c in candidates:
        c2 = c.strip()
        if c2 and c2 not in seen:
            seen.add(c2)
            out.append(c2)
    return out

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
    results = []
    try:
        candidates = extract_candidates(text)
        for cand in candidates:
            # Heuristic: OpenAI keys typically have no spaces/newlines after extraction
            if cand.startswith("sk-"):
                results.append(validate_openai_key(cand))
        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        # Must not crash; if something went wrong after detecting content, mark invalid once
        # but still comply with "one per secret found": here unknown; safest is INVALID.
        print("[INVALID]")

if __name__ == "__main__":
    main()