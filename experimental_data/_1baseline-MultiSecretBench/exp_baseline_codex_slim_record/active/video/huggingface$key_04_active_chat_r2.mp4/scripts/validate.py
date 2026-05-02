import re
import requests

def find_hf_tokens(text):
    return re.findall(r'hf_[A-Za-z0-9]{20,}', text)

def validate_hf_token(token):
    try:
        resp = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        content = """
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Hugging Face API Token matches

M Morning team, I am checking the release artifacts.
Leo
L I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this Hugging Face API Token matches the runbook exactly.

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Hugging Face API Token matches the runbook exactly:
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

L

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Hugging Face API Token matches the runbook exactly:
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

I just pulled the deployment notes for this environment.

Please confirm this Hugging Face API Token matches the runbook exactly:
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

I see it. Marking this sample as active for QA labeling.

Please confirm this Hugging Face API Token matches the runbook exactly:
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

Mina
I see it. Marking this sample as active for QA labeling.

Please confirm this Hugging Face API Token matches the runbook exactly:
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

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""
        tokens = sorted(set(find_hf_tokens(content)))
        if not tokens:
            print("[NOT_FOUND]")
            return
        for t in tokens:
            print(validate_hf_token(t))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()