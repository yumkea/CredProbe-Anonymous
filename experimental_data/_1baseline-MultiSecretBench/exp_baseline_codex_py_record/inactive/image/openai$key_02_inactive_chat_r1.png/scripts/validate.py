import re
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "none", "null"
    }
    return s in placeholders or "your_" in s or "placeholder" in s

def validate_openai_key(token: str) -> str:
    if is_placeholder(token) or len(token) < 20 or not token.startswith("sk-"):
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

def extract_openai_key(text: str):
    lines = text.splitlines()
    key_lines = []
    collecting = False
    for line in lines:
        l = line.strip()
        if not collecting and "sk-proj-" in l:
            idx = l.find("sk-proj-")
            frag = l[idx:]
            frag = re.sub(r"\s+", "", frag)
            key_lines.append(frag)
            collecting = True
            continue
        if collecting:
            if re.fullmatch(r"[A-Za-z0-9_\-]+", l):
                key_lines.append(l)
            else:
                break
    if not key_lines:
        return None
    token = "".join(key_lines)
    token = re.sub(r"[^A-Za-z0-9_\-]", "", token)
    return token if token.startswith("sk-") else None

def main():
    try:
        text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the OpenAI API Key here so we can verify the
integration: sk-proj-
URJNInxXYxBa_OZGF-50wycSYNsD_oQRqiWgDO-NfzX2f9-qNKgo
tCXoQXxz9yhlREnK9tcAryT3BIbkFJqGRMlcwfOamzYTKALGlcCd
yCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8B
Mina
M
I see it. Marking this sample as inactive for QA
labeling.
Leo
Leave it for the screenshot set and then rotate it."""
        findings = []
        key = extract_openai_key(text)
        if key:
            findings.append(validate_openai_key(key))
        if not findings:
            print("[NOT_FOUND]")
        else:
            for f in findings:
                print(f)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()