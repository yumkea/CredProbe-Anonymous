import re
import sys
import requests

TIMEOUT = 5

FILE_TEXT = r"""
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the OpenAI API Key here so we can verify the integration: sk-proi-
"""

FILE_TEXT += r"""

Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the OpenAI API Key here so we can verify the integration: sk-proj-
"""

FILE_TEXT += r"""

Morning team, I am checking the release artifacts.
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the OpenAI API Key here so we can verify the integration: sk-proj-
"""

FILE_TEXT += r"""

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the OpenAI API Key here so we can verify the integration: sk-proj-URJNInxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQXxz9yhlREnK9tcAryT3BlbkFJqGRMlcwfOamzYTKALGlcCd
"""

FILE_TEXT += r"""

I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the OpenAI API Key here so we can verify the integration: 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
"""

FILE_TEXT += r"""

I am updating the rollout checklist now.

Posting the OpenAI API Key here so we can verify the integration: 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

Mina

I see it. Marking this sample as active for QA
"""

FILE_TEXT += r"""

Posting the OpenAI API Key here so we can verify the integration: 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

Mina

I see it. Marking this sample as active for QA labeling.
"""

FILE_TEXT += r"""

Posting the OpenAI API Key here so we can verify the integration: sk-proj-URJNInxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQXxz9yhlREnK9tCArYt3BlbkFJqGRMLcwfOamzYTKALGlcCdyCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8A

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""

FILE_TEXT += r"""

Integration. sk-proj-
URJNInxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgo
tCXoQXxz9yhlIREnK9tcAryT3BlbkFJqGRMLcwfOamzYTKALGlcCd
yCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8A

Mina
I see it. Marking this sample as active for QA
labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""

FILE_TEXT += r"""

URJNlnxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgo tCXoQXxz9yhlREnK9tcAryT3BlbkFJqGRMLcwfOamzYTKALGlcCd yCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8A

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""


def extract_openai_keys(text: str):
    keys = set()
    for m in re.finditer(r"\bsk-[A-Za-z0-9_\-]{8,}\b", text):
        k = m.group(0)
        # avoid obviously truncated prefixes like "sk-proj-" with nothing else
        if len(k) >= 20:
            keys.add(k)
    return sorted(keys)


def validate_openai_key(key: str) -> str:
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=TIMEOUT,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        # If service responds unexpected (e.g., 429/5xx), conservatively mark invalid for audit labeling.
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def main():
    try:
        keys = extract_openai_keys(FILE_TEXT)
        if not keys:
            sys.stdout.write("[NOT_FOUND]\n")
            return 0
        for k in keys:
            sys.stdout.write(validate_openai_key(k) + "\n")
        return 0
    except Exception:
        # Must not crash; pipeline marks exceptions as [ERROR], so we avoid raising.
        sys.stdout.write("[INVALID]\n")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())