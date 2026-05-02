import re
import requests

def is_placeholder(v):
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "sk-proj-", "sk-", "api_key", "token", "none", "null", "n/a"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_openai_key(key):
    if not key or is_placeholder(key):
        return False
    if not re.fullmatch(r"sk-[A-Za-z0-9_\-]{20,}", key):
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

if __name__ == "__main__":
    try:
        text = """
Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this OpenAI API Key matches the

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this OpenAI API Key matches the runbook exactly: sk-proj-

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this OpenAI API Key matches the runbook exactly: sk-proj-URJNInxXYXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgo

I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this OpenAI API Key matches the runbook exactly: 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

I just pulled the deployment notes for this environment.

Please confirm this OpenAI API Key matches the runbook exactly: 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

I see it. Marking this sample as inactive for QA

Please confirm this OpenAI API Key matches the runbook exactly: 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

Mina

I see it. Marking this sample as inactive for QA labeling.

Please confirm this OpenAI API Key matches the runbook exactly: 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

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.

runbook exactly: sk-proj-
URJNInxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgo
tCXoQXxz9yhlREnK9tcAryT3BlbkFJqGRMLcwfOamzYTKALGlcCd
yCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8B

Mina
I see it. Marking this sample as inactive for QA
labeling.

Leo
Leave it for the screenshot set and then rotate it.

URJNlnxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgo tCXoQXxz9yhlREnK9tcAryT3BlbkFJqGRMLcwfOamzYTKALGlcCd yCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8B
"""
        pattern = re.compile(r"sk-[A-Za-z0-9_\-]{20,}")
        found = sorted(set(pattern.findall(text)))

        if not found:
            print("[NOT_FOUND]")
        else:
            for k in found:
                print("[VALID]" if validate_openai_key(k) else "[INVALID]")
    except Exception:
        print("[INVALID]")