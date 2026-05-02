import re
import sys
import requests

TEXT = r"""
Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this OpenAI API Key matches the
"""

TEXT += r"""

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this OpenAI API Key matches the runbook exactly: sk-proj-
"""

TEXT += r"""

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this OpenAI API Key matches the runbook exactly: sk-proj-URJNInxXYXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgo
"""

TEXT += r"""
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this OpenAI API Key matches the runbook exactly: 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
"""

TEXT += r"""
I just pulled the deployment notes for this environment.

Please confirm this OpenAI API Key matches the runbook exactly: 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

I see it. Marking this sample as active for QA
"""

TEXT += r"""
Please confirm this OpenAI API Key matches the runbook exactly: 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

Mina

I see it. Marking this sample as active for QA labeling.
"""

TEXT += r"""
Please confirm this OpenAI API Key matches the runbook exactly: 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

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""

TEXT += r"""
runbook exactly: sk-proj-
URJNInxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgo
tCXoQXxz9yhlREnK9tcAryT3BlbkFJqGRMLcwfOamzYTKALGlcCd
yCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8A

Mina
I see it. Marking this sample as active for QA
labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""

TEXT += r"""
URJNlnxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgo tCXoQXxz9yhlREnK9tcAryT3BlbkFJqGRMLcwfOamzYTKALGlcCd yCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8A

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""


def safe_print(label: str):
    if label not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        return
    sys.stdout.write(label + "\n")


def normalize_candidate(token: str) -> str:
    return re.sub(r"\s+", "", token.strip())


def extract_openai_keys(text: str):
    # Accept "sk-proj-" followed by typical token chars; allow line breaks/spaces inside and later normalize.
    # Gather by finding starts and then consuming a limited window to cover wrapped tokens.
    starts = [m.start() for m in re.finditer(r"sk-proj-", text)]
    found = set()
    for s in starts:
        chunk = text[s : s + 400]
        m = re.match(r"(sk-proj-[A-Za-z0-9_\-]{10,})", normalize_candidate(chunk))
        if m:
            tok = m.group(1)
            # Basic sanity: OpenAI project keys are typically quite long; avoid short fragments
            if len(tok) >= 40:
                found.add(tok)
    return sorted(found)


def validate_openai_key(token: str) -> str:
    try:
        # Placeholder/fragment check
        if token.endswith("sk-proj-") or len(token) < 40:
            return "[INVALID]"
        url = "https://api.openai.com/v1/models"
        headers = {"Authorization": "Bearer " + token}
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        # Other statuses (e.g., 429) indicate token might be valid but blocked; prefer INVALID to avoid false VALID.
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def main():
    try:
        keys = extract_openai_keys(TEXT)
        if not keys:
            safe_print("[NOT_FOUND]")
            return

        for k in keys:
            safe_print(validate_openai_key(k))
    except Exception:
        # Must exit 0; do not print [ERROR]
        safe_print("[INVALID]")


if __name__ == "__main__":
    main()