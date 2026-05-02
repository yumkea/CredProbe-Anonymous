import re
import requests

def is_placeholder(v: str) -> bool:
    x = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "sample", "dummy", "null", "none", "n/a", "na", "sk-proj-", "sk-proi-"
    }
    return x in placeholders or x.startswith("your_") or x.endswith("_here")

def validate_openai_key(key: str) -> str:
    try:
        if not key or len(key) < 20 or is_placeholder(key):
            return "[INVALID]"
        if not re.fullmatch(r"sk-[A-Za-z0-9_\-]+", key):
            return "[INVALID]"
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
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
    text = r"""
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

Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the OpenAI API Key here so we can verify the integration: sk-proj-URJNInxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQXxz9yhlREnK9tcAryT3BlbkFJqGRMlcwfOamzYTKALGlcCd

I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the OpenAI API Key here so we can verify the integration: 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

I am updating the rollout checklist now.

Posting the OpenAI API Key here so we can verify the integration: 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

Mina

I see it. Marking this sample as inactive for QA

Posting the OpenAI API Key here so we can verify the integration: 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

Mina

I see it. Marking this sample as inactive for QA labeling.

Posting the OpenAI API Key here so we can verify the integration: sk-proj-URJNInxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQXxz9yhlREnK9tCArYt3BlbkFJqGRMLcwfOamzYTKALGlcCdyCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8B

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.

Integration. sk-proj-
URJNInxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgo
tCXoQXxz9yhlIREnK9tcAryT3BlbkFJqGRMLcwfOamzYTKALGlcCd
yCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8B

Mina
I see it. Marking this sample as inactive for QA
labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""
    try:
        found = set()

        for m in re.finditer(r"sk-[A-Za-z0-9_\-]{6,}", text):
            found.add(m.group(0))

        split_pat = re.compile(r"sk-proj-\s*([A-Za-z0-9_\-\s]{40,300})", re.MULTILINE)
        for m in split_pat.finditer(text):
            tail = re.sub(r"\s+", "", m.group(1))
            cand = "sk-proj-" + tail
            if len(cand) >= 20:
                found.add(cand)

        if not found:
            print("[NOT_FOUND]")
            return

        for key in sorted(found):
            print(validate_openai_key(key))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()