import re
import base64
import json
import requests

def is_placeholder(s: str) -> bool:
    t = s.strip().lower()
    if not t:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "placeholder", "example", "test", "xxxx", "xxx", "sample",
        "inactive"
    ]
    return any(p in t for p in placeholders)

def extract_openai_keys(text: str):
    # Allow keys split by newlines/spaces after "sk-"
    # Join fragments that look like the key body until a non-key-ish line appears.
    keys = []
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if "sk-" in line:
            idx = line.find("sk-")
            cand = line[idx:].strip()
            # Continue collecting subsequent lines if they look like key continuation
            j = i + 1
            while j < len(lines):
                nxt = lines[j].strip()
                if not nxt:
                    break
                # Heuristic: continuation is mostly URL-safe/base64-ish characters, no spaces
                if re.fullmatch(r"[A-Za-z0-9_\-]+", nxt):
                    cand += nxt
                    j += 1
                    continue
                break
            # Basic sanity for OpenAI-like keys
            if cand.startswith("sk-") and len(cand) >= 20:
                keys.append(cand)
            i = j
            continue
        i += 1
    # Deduplicate
    out = []
    seen = set()
    for k in keys:
        if k not in seen:
            seen.add(k)
            out.append(k)
    return out

def validate_openai_key(key: str) -> bool:
    # Live validation per instructions: call /v1/models
    if is_placeholder(key):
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
        # Other statuses: treat as invalid to avoid false positives
        return False
    except Exception:
        return False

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
    findings = []
    keys = extract_openai_keys(text)
    for k in keys:
        findings.append(("openai_key", k))

    if not findings:
        print("[NOT_FOUND]")
        return

    for _, val in findings:
        ok = validate_openai_key(val)
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; print invalid line(s) as best-effort
        print("[INVALID]")