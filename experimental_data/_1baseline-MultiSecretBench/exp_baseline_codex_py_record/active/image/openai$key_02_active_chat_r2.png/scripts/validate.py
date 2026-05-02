import re
import requests

def is_placeholder(v: str) -> bool:
    if not v:
        return True
    low = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "na", "n/a", "none", "null"
    }
    if low in placeholders:
        return True
    return False

def validate_openai_key(token: str) -> str:
    try:
        if is_placeholder(token) or len(token) < 20 or not token.startswith("sk-"):
            return "[INVALID]"
        url = "https://api.openai.com/v1/models"
        headers = {"Authorization": f"Bearer {token}"}
        resp = requests.get(url, headers=headers, timeout=5)
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this OpenAI API Key matches the runbook exactly: sk-proj-
URJNlnxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgo
tCXoQXxz9yhlREnK9tcAryT3BlbkFJqGRMlcwfOamzYTKALGlcCd
yCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8A
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
        labels = []

        m = re.search(r"sk-proj-\s*([A-Za-z0-9_\-\n]+)", text)
        if m:
            raw = m.group(1)
            cleaned = re.sub(r"\s+", "", raw)
            token = "sk-proj-" + cleaned
            labels.append(validate_openai_key(token))

        if labels:
            for lb in labels:
                print(lb)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()