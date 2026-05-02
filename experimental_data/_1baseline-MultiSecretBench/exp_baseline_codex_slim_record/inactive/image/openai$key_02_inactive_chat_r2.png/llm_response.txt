import re
import requests

def is_placeholder(v: str) -> bool:
    low = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "none", "null"
    }
    return low in placeholders or "your_" in low or "placeholder" in low

def validate_openai_key(token: str) -> str:
    if not token or is_placeholder(token):
        return "[INVALID]"
    if not token.startswith("sk-") or len(token) < 20:
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this OpenAI API Key matches the runbook exactly: sk-proj-
URJNlnxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgo
tCXoQXxz9yhlREnK9tcAryT3BIbkFJqGRMlcwfOamzYTKALGlcCd
yCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8B
Mina
M
I see it. Marking this sample as inactive for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
    lines = text.splitlines()
    found = []

    for i, line in enumerate(lines):
        if "sk-proj-" in line:
            key = line.split("sk-proj-", 1)[1].strip()
            j = i + 1
            while j < len(lines):
                nxt = lines[j].strip()
                if re.fullmatch(r"[A-Za-z0-9_\-]{20,}", nxt):
                    key += nxt
                    j += 1
                else:
                    break
            candidate = "sk-proj-" + key
            if len(candidate) >= 30:
                found.append(candidate)

    if not found:
        print("[NOT_FOUND]")
        return

    for token in found:
        print(validate_openai_key(token))

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")