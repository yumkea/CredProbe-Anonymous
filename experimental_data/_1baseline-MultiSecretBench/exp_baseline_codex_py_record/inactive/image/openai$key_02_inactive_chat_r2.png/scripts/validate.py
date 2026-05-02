import re
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "inactive"
    }
    return s in placeholders or "your_" in s or "placeholder" in s

def validate_openai_key(token: str) -> bool:
    if not token or is_placeholder(token):
        return False
    if not token.startswith("sk-"):
        return False
    if len(token) < 20:
        return False
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def extract_openai_keys(text: str):
    keys = []
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if "OpenAI API Key" in line and "sk-" in line:
            idx = line.find("sk-")
            start = line[idx:].strip()
            parts = [start]
            j = i + 1
            while j < len(lines):
                nxt = lines[j].strip()
                if not nxt:
                    break
                if re.fullmatch(r"[A-Za-z0-9_\-]+", nxt):
                    parts.append(nxt)
                    j += 1
                    continue
                break
            candidate = "".join(parts)
            keys.append(candidate)
    # fallback generic token pattern
    for m in re.finditer(r"\bsk-[A-Za-z0-9_\-]{20,}\b", text):
        keys.append(m.group(0))
    # dedupe
    out = []
    seen = set()
    for k in keys:
        if k not in seen:
            seen.add(k)
            out.append(k)
    return out

if __name__ == "__main__":
    try:
        file_content = """Mina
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
        findings = extract_openai_keys(file_content)
        if not findings:
            print("[NOT_FOUND]")
        else:
            for token in findings:
                print("[VALID]" if validate_openai_key(token) else "[INVALID]")
    except Exception:
        print("[INVALID]")