import re
import base64
import json
import requests

TEXT = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the OpenAI API Key here so we can verify the
integration: sk-proj-
URJNInxXYxBa_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgo
tCXoQXxz9yhlREnK9tcAryT3BIbkFJqGRMlcwfOamzYTKALGlcCd
yCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8A
Mina
M
I see it. Marking this sample as active for QA
labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

PLACEHOLDERS = {
    "xxx", "xxxx", "changeme", "change_me", "your_key_here", "yourapikeyhere",
    "your_api_key_here", "todo", "<placeholder>", "placeholder", "example", "test", "sample"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    if v.startswith("sk-") and ("example" in v or "test" in v):
        return True
    return False

def extract_openai_keys(text: str):
    # capture "sk-..." sequences possibly broken by newlines/spaces after a hyphen
    keys = set()
    m = re.search(r"(sk-(?:proj-)?)([\s\S]{10,400})", text, re.IGNORECASE)
    if m:
        prefix = m.group(1)
        tail = m.group(2)
        # stop at next obvious speaker line or sentence boundary; conservative
        stop = re.search(r"\n[A-Z][a-z]{1,20}\n", tail)
        if stop:
            tail = tail[:stop.start()]
        cleaned = re.sub(r"[ \t\r\n]+", "", tail)
        cleaned = re.sub(r"[^\w\-]+", "", cleaned)
        token = prefix + cleaned
        token = re.sub(r"-{2,}", "-", token)
        if token.lower().startswith("sk-") and len(token) >= 20:
            keys.add(token)
    # also find any contiguous token-like strings with sk- prefix
    for mm in re.finditer(r"\bsk-(?:proj-)?[A-Za-z0-9_\-]{10,300}\b", re.sub(r"\s+", "", text)):
        keys.add(mm.group(0))
    return list(keys)

def validate_openai_key_live(token: str) -> bool:
    # Live validation: call OpenAI models endpoint; timeout required.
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

def main():
    found = []

    # OpenAI token
    for tok in extract_openai_keys(TEXT):
        found.append(("openai", tok))

    outputs = []
    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        try:
            if is_placeholder(val) or len(val) < 20:
                outputs.append("[INVALID]")
                continue
            if kind == "openai":
                outputs.append("[VALID]" if validate_openai_key_live(val) else "[INVALID]")
            else:
                outputs.append("[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
        return
    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # must not raise; print INVALID rather than crashing
        print("[INVALID]")