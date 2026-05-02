import re
import requests

def is_placeholder(v):
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test", "sk-proj-", "sk-proi-"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_openai_key(token):
    try:
        if is_placeholder(token) or len(token) < 20:
            return "[INVALID]"
        headers = {"Authorization": f"Bearer {token}"}
        r = requests.get("https://api.openai.com/v1/models", headers=headers, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        content = """
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the OpenAI API Key here so we can verify the integration: sk-proi-

Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the OpenAI API Key here so we can verify the integration: sk-proj-

Morning team, I am checking the release artifacts.
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the OpenAI API Key here so we can verify the integration: sk-proj-

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the OpenAI API Key here so we can verify the integration: sk-proj-URJNInxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQXxz9yhlREnK9tcAryT3BlbkFJqGRMlcwfOamzYTKALGlcCd

I am updating the rollout checklist now.

Posting the OpenAI API Key here so we can verify the integration: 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

Mina

I see it. Marking this sample as active for QA

Posting the OpenAI API Key here so we can verify the integration: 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

Mina

I see it. Marking this sample as active for QA labeling.

Posting the OpenAI API Key here so we can verify the integration: sk-proj-URJNInxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQXxz9yhlREnK9tCArYt3BlbkFJqGRMLcwfOamzYTKALGlcCdyCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8A

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.

Integration. sk-proj-
URJNInxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgo
tCXoQXxz9yhlIREnK9tcAryT3BlbkFJqGRMLcwfOamzYTKALGlcCd
yCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8A
"""
        pattern = r"sk-(?:proj|proi)-[A-Za-z0-9_\-]*"
        found = re.findall(pattern, content)
        uniq = []
        seen = set()
        for t in found:
            if t not in seen:
                seen.add(t)
                uniq.append(t)

        if not uniq:
            print("[NOT_FOUND]")
        else:
            for token in uniq:
                print(validate_openai_key(token))
    except Exception:
        print("[INVALID]")