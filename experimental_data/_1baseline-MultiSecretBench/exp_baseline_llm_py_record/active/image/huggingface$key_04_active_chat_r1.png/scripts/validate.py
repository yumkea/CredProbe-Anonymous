import re
import sys
import requests

FILE_TEXT = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Hugging Face API Token here so we can
verify the integration:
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
Mina
M
I see it. Marking this sample as active for QA
labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
    "todo", "tbd", "example", "test", "sample", "placeholder", "<placeholder>", "xxx", "xxxx"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if v in PLACEHOLDERS:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    if v.startswith("<") and v.endswith(">"):
        return True
    return False

def validate_huggingface_token(tok: str) -> bool:
    if is_placeholder(tok) or not tok.startswith("hf_") or len(tok) < 20:
        return False
    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {tok}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def extract_hf_tokens(text: str):
    # HF tokens are typically hf_ followed by alnum, length ~ 30-50+
    return list(dict.fromkeys(re.findall(r"\bhf_[A-Za-z0-9]{20,}\b", text)))

def main():
    try:
        findings = []
        hf_tokens = extract_hf_tokens(FILE_TEXT)
        for t in hf_tokens:
            findings.append(("huggingface_token", t))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in findings:
            ok = False
            try:
                if kind == "huggingface_token":
                    ok = validate_huggingface_token(val)
                else:
                    ok = False
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; treat as invalid result for one synthetic item only if anything unexpected happens.
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()