import re
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "your_api_key_here", "replace_me", "dummy", "sample"
    }
    return s in placeholders or s.startswith("sk-proj-your_")

def validate_openai_key(token: str) -> str:
    if not token or len(token) < 20 or is_placeholder(token):
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_tokens(text: str):
    compact = text.replace("\r", "")
    pattern_multiline = re.compile(r"(sk-proj-[A-Za-z0-9_\-]+(?:\s*[A-Za-z0-9_\-]+)+)")
    found = []

    for m in pattern_multiline.finditer(compact):
        raw = m.group(1)
        token = re.sub(r"\s+", "", raw)
        if token.startswith("sk-proj-"):
            found.append(token)

    pattern_single = re.compile(r"\b(sk-[A-Za-z0-9_\-]{20,})\b")
    for m in pattern_single.finditer(compact):
        found.append(m.group(1))

    uniq = []
    seen = set()
    for t in found:
        if t not in seen:
            seen.add(t)
            uniq.append(t)
    return uniq

def main():
    file_content = """Mina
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
    try:
        tokens = extract_tokens(file_content)
        if not tokens:
            print("[NOT_FOUND]")
            return
        for t in tokens:
            print(validate_openai_key(t))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()