import re
import requests

def validate_hf_token(token: str) -> bool:
    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {token}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    try:
        content = """Mina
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
        found_any = False
        outputs = []

        # HuggingFace token detection (hf_)
        for m in re.finditer(r'(?<![A-Za-z0-9_])(hf_[A-Za-z0-9]{20,})(?![A-Za-z0-9_])', content):
            found_any = True
            tok = m.group(1)
            outputs.append("[VALID]" if validate_hf_token(tok) else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)
    except Exception:
        # Must not crash; if anything unexpected happens, treat as invalid finding if any,
        # otherwise as not found.
        try:
            print("[NOT_FOUND]")
        except Exception:
            pass

if __name__ == "__main__":
    main()