import re
import sys
import requests

TEXT = r"""
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the OpenAI API Key here so we can verify the integration: sk-proi-
"""

TEXT += r"""

Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the OpenAI API Key here so we can verify the integration: sk-proj-
"""

TEXT += r"""

Morning team, I am checking the release artifacts.
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the OpenAI API Key here so we can verify the integration: sk-proj-
"""

TEXT += r"""

Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the OpenAI API Key here so we can verify the integration: sk-proj-URJNInxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQXxz9yhlREnK9tcAryT3BlbkFJqGRMlcwfOamzYTKALGlcCd
"""

TEXT += r"""

I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the OpenAI API Key here so we can verify the integration: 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
"""

TEXT += r"""

I am updating the rollout checklist now.

Posting the OpenAI API Key here so we can verify the integration: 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

Mina

I see it. Marking this sample as inactive for QA
"""

TEXT += r"""

Posting the OpenAI API Key here so we can verify the integration: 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

Mina

I see it. Marking this sample as inactive for QA labeling.
"""

TEXT += r"""

Posting the OpenAI API Key here so we can verify the integration: sk-proj-URJNInxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQXxz9yhlREnK9tCArYt3BlbkFJqGRMLcwfOamzYTKALGlcCdyCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8B

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""

TEXT += r"""

Integration. sk-proj-
URJNInxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgo
tCXoQXxz9yhlIREnK9tcAryT3BlbkFJqGRMLcwfOamzYTKALGlcCd
yCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8B
"""

TEXT += r"""

URJNlnxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgo tCXoQXxz9yhlREnK9tcAryT3BlbkFJqGRMLcwfOamzYTKALGlcCd yCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8B
"""


def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'")
    if not v:
        return True
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_key", "your_api_key", "your_token",
        "todo", "tbd", "example", "sample", "test", "dummy", "<placeholder>",
        "xxxx", "xxx", "sk-proj-", "sk-proi-", "sk-"
    ]
    if low in placeholders:
        return True
    if re.fullmatch(r"[xX\-\_]{4,}", v):
        return True
    return False


def extract_openai_keys(text: str):
    # Capture contiguous key-like segments; allow typical OpenAI key chars
    # Avoid grabbing "sk-proj-" with nothing after.
    pat = re.compile(r"\bsk-(?:proj|proi)-[A-Za-z0-9_\-]{10,}\b")
    keys = set(pat.findall(text))

    # Also handle line-broken key after "sk-proj-" by stitching near occurrences
    # Collect sequences after "sk-proj-" across nearby whitespace/newlines.
    stitch_pat = re.compile(r"sk-proj-\s*([A-Za-z0-9_\-\s]{30,300})", re.MULTILINE)
    for m in stitch_pat.finditer(text):
        chunk = m.group(1)
        chunk = re.sub(r"\s+", "", chunk)
        if re.fullmatch(r"[A-Za-z0-9_\-]{30,300}", chunk):
            candidate = "sk-proj-" + chunk
            if len(candidate) >= 25:
                keys.add(candidate)
    return sorted(keys)


def validate_openai_key_live(key: str) -> bool:
    # Live validation: https://api.openai.com/v1/models
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": "Bearer " + key},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Other statuses treated as invalid (cannot confirm usable)
        return False
    except Exception:
        return False


def main():
    try:
        found_any = False
        keys = extract_openai_keys(TEXT)

        # Also detect truncated placeholders explicitly present
        truncated = set(re.findall(r"\bsk-(?:proj|proi)-\b", TEXT))
        for t in truncated:
            # treat as found, but invalid placeholder
            found_any = True
            print("[INVALID]")

        for k in keys:
            found_any = True
            if is_placeholder(k) or len(k) < 25:
                print("[INVALID]")
                continue
            ok = validate_openai_key_live(k)
            print("[VALID]" if ok else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; per instructions print INVALID on error
        try:
            print("[INVALID]")
        except Exception:
            pass


if __name__ == "__main__":
    main()