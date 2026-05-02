import re
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "example", "test", "sample", "dummy"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_hf_token(token: str) -> bool:
    if not re.fullmatch(r"hf_[A-Za-z0-9]{30,}", token):
        return False
    if is_placeholder(token):
        return False
    try:
        resp = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this
environment.
Please confirm this Hugging Face API Token matches
the runbook exactly:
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
Mina
M
I see it. Marking this sample as active for QA
labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
    try:
        findings = []
        hf_tokens = re.findall(r"\bhf_[A-Za-z0-9]{10,}\b", text)
        for t in hf_tokens:
            findings.append(("hf_token", t))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "hf_token":
                print("[VALID]" if validate_hf_token(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()