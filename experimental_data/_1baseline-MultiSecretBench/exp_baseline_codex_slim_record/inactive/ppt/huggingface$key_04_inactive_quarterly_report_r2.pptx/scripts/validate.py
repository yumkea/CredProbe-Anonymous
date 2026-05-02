import re
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = [
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none"
    ]
    return s in placeholders or any(p in s for p in ["your_", "_here", "placeholder"])

def validate_hf_token(token: str) -> bool:
    if not re.fullmatch(r"hf_[A-Za-z0-9]{30,}", token or ""):
        return False
    if is_placeholder(token):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    try:
        findings = []
        text = """Quarterly Report
Project: ShadowForge
Secret Type: Hugging Face API Token
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: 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
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        hf_matches = re.findall(r"\bhf_[A-Za-z0-9]{30,}\b", text)
        for t in hf_matches:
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