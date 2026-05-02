import re
import requests

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none"
    }
    if s in placeholders:
        return True
    if "your_" in s or "placeholder" in s:
        return True
    return False

def validate_openai_key(token: str) -> str:
    if not token or is_placeholder(token):
        return "[INVALID]"
    if not token.startswith("sk-"):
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

if __name__ == "__main__":
    try:
        text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the OpenAI API Key here so we can verify the
integration: sk-proj-
URJNInxXYxBa_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgo
tCXoQXxz9yhlREnK9tcAryT3BIbkFJqGRMlcwfOamzYTKALGlcCd
yCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8A
Mina
M
I see it. Marking this sample as active for QA
labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
        lines = text.splitlines()
        found = []

        for i, line in enumerate(lines):
            if "integration:" in line and "sk-proj-" in line:
                token = line.split("integration:", 1)[1].strip()
                j = i + 1
                while j < len(lines):
                    nxt = lines[j].strip()
                    if re.fullmatch(r"[A-Za-z0-9_\-]+", nxt):
                        token += nxt
                        j += 1
                    else:
                        break
                found.append(("openai", token))
                break

        if not found:
            print("[NOT_FOUND]")
        else:
            for typ, val in found:
                if typ == "openai":
                    print(validate_openai_key(val))
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")