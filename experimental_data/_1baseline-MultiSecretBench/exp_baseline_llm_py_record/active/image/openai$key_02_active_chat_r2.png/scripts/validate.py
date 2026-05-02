import base64
import json
import re
import sys
import requests

def validate_openai_key(key: str) -> str:
    try:
        if not isinstance(key, str) or not key.startswith("sk-") or len(key) < 20:
            return "[INVALID]"
        if re.search(r"\b(your[_-]?key|changeme|todo|example|test|xxx|placeholder)\b", key, re.IGNORECASE):
            return "[INVALID]"
        url = "https://api.openai.com/v1/models"
        headers = {"Authorization": f"Bearer {key}"}
        resp = requests.get(url, headers=headers, timeout=5)
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    labels = []

    text = (
        "Mina\n"
        "M\n"
        "Morning team, I am checking the release artifacts.\n"
        "Leo\n"
        "I am in the bridge and watching the logs.\n"
        "I just pulled the deployment notes for this environment.\n"
        "Please confirm this OpenAI API Key matches the runbook exactly: sk-proj-\n"
        "URJNlnxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgo\n"
        "tCXoQXxz9yhlREnK9tcAryT3BlbkFJqGRMlcwfOamzYTKALGlcCd\n"
        "yCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8A\n"
        "Mina\n"
        "M\n"
        "I see it. Marking this sample as active for QA labeling.\n"
        "Leo\n"
        "Leave it for the screenshot set and then rotate it.\n"
    )

    # Extract OpenAI key spread across lines after "sk-proj-"
    m = re.search(r"(sk-proj-)([A-Za-z0-9_\- \r\n]{40,})", text)
    if m:
        suffix = re.split(r"\n(?:Mina|Leo)\b", m.group(2), maxsplit=1)[0]
        candidate = (m.group(1) + suffix)
        candidate = re.sub(r"\s+", "", candidate)
        candidate = candidate.strip()
        if candidate.startswith("sk-") and len(candidate) >= 30:
            labels.append(validate_openai_key(candidate))

    if not labels:
        print("[NOT_FOUND]")
    else:
        for lab in labels:
            if lab not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                lab = "[INVALID]"
            print(lab)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)