import re
import sys
import base64
import json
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
I see it. Marking this sample as inactive for QA
labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

PLACEHOLDER_RE = re.compile(
    r"^(?:x{3,}|changeme|change_me|your[_-]?(?:api[_-]?key|token|key|secret|password)[_-]?here|todo|tbd|placeholder|example|test|null|none)$",
    re.IGNORECASE,
)

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'")
    return bool(PLACEHOLDER_RE.match(v))

def validate_hf_token(token: str) -> bool:
    if not token.startswith("hf_"):
        return False
    if len(token) < 20 or len(token) > 200:
        return False
    if is_placeholder(token):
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
        found = []

        # HuggingFace token
        for m in re.finditer(r"\bhf_[A-Za-z0-9]{10,}\b", FILE_TEXT):
            found.append(("hf_token", m.group(0)))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            ok = False
            try:
                if typ == "hf_token":
                    ok = validate_hf_token(val)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not crash; do not print [ERROR]
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)