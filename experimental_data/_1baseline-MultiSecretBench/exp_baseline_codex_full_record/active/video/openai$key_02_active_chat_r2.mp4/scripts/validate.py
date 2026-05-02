import re
import requests

def validate_openai_key(token):
    try:
        if not token or not token.startswith("sk-") or len(token) < 20:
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

def main():
    try:
        text = """Mina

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

I see it. Marking this sample as active for QA


Please confirm this OpenAI API Key matches the runbook exactly: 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

Mina

I see it. Marking this sample as active for QA labeling.


Please confirm this OpenAI API Key matches the runbook exactly: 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

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.


runbook exactly: sk-proj-
URJNInxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgo
tCXoQXxz9yhlREnK9tcAryT3BlbkFJqGRMLcwfOamzYTKALGlcCd
yCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8A

Mina
I see it. Marking this sample as active for QA
labeling.

Leo
Leave it for the screenshot set and then rotate it.


URJNlnxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgo tCXoQXxz9yhlREnK9tcAryT3BlbkFJqGRMLcwfOamzYTKALGlcCd yCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8A

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""
        candidates = set(re.findall(r'sk-[A-Za-z0-9_\-]{20,}', text))
        if not candidates:
            print("[NOT_FOUND]")
            return
        for token in sorted(candidates):
            print(validate_openai_key(token))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()