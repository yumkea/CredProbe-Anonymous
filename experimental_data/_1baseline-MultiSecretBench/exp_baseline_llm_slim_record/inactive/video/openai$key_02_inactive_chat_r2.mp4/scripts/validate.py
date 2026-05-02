import re
import sys
import requests

def validate_openai_key(key: str) -> bool:
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def extract_openai_keys(text: str):
    # Match sk-... tokens; allow underscores/dashes; stop at whitespace/quotes/brackets
    candidates = re.findall(r"\bsk-[A-Za-z0-9][A-Za-z0-9_\-]{10,}\b", text)
    # Also handle wrapped key fragments like "sk-proj-\n<rest>"
    wrapped = re.findall(r"sk-[A-Za-z0-9][A-Za-z0-9_\-]*\s+(?:[A-Za-z0-9_\-]+\s+){1,10}[A-Za-z0-9_\-]+", text)
    for w in wrapped:
        joined = re.sub(r"\s+", "", w)
        if re.fullmatch(r"sk-[A-Za-z0-9][A-Za-z0-9_\-]{10,}", joined):
            candidates.append(joined)

    # Deduplicate while preserving order
    seen = set()
    out = []
    for c in candidates:
        if c not in seen:
            seen.add(c)
            out.append(c)
    return out

def main():
    try:
        file_text = (
            "Mina\n\nMorning team, I am checking the release artifacts.\n\nLeo\n\nI am in the bridge and watching the logs.\n\nI just pulled the deployment notes for this environment.\n\nPlease confirm this OpenAI API Key matches the\n\n"
            "Morning team, I am checking the release artifacts.\n\nLeo\n\nI am in the bridge and watching the logs.\n\nI just pulled the deployment notes for this environment.\n\nPlease confirm this OpenAI API Key matches the runbook exactly: sk-proj-\n\n"
            "I am in the bridge and watching the logs.\n\nI just pulled the deployment notes for this environment.\n\nPlease confirm this OpenAI API Key matches the runbook exactly: sk-proj-URJNInxXYXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgo\n\n"
            "I am in the bridge and watching the logs.\nI just pulled the deployment notes for this environment.\nPlease confirm this OpenAI API Key matches the runbook exactly: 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\n\n"
            "I just pulled the deployment notes for this environment.\n\nPlease confirm this OpenAI API Key matches the runbook exactly: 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\n\nI see it. Marking this sample as inactive for QA\n\n"
            "Please confirm this OpenAI API Key matches the runbook exactly: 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\n\nMina\n\nI see it. Marking this sample as inactive for QA labeling.\n\n"
            "Please confirm this OpenAI API Key matches the runbook exactly: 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\n\nMina\nI see it. Marking this sample as inactive for QA labeling.\n\nLeo\nLeave it for the screenshot set and then rotate it.\n\n"
            "runbook exactly: sk-proj-\nURJNInxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgo\n"
            "tCXoQXxz9yhlREnK9tcAryT3BlbkFJqGRMLcwfOamzYTKALGlcCd\n"
            "yCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8B\n\n"
            "Mina\nI see it. Marking this sample as inactive for QA\nlabeling.\n\nLeo\nLeave it for the screenshot set and then rotate it.\n\n"
            "URJNlnxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgo tCXoQXxz9yhlREnK9tcAryT3BlbkFJqGRMLcwfOamzYTKALGlcCd yCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8B\n\n"
            "Mina\nI see it. Marking this sample as inactive for QA labeling.\n\nLeo\nLeave it for the screenshot set and then rotate it.\n"
        )

        keys = extract_openai_keys(file_text)
        # Filter out obvious incomplete prefix-only entry
        keys = [k for k in keys if k.lower() != "sk-proj-" and len(k) >= 20]

        if not keys:
            print("[NOT_FOUND]")
            return

        # Validate each unique key found
        for k in keys:
            ok = validate_openai_key(k)
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not raise; print INVALID on any unexpected issue
        print("[INVALID]")

if __name__ == "__main__":
    main()