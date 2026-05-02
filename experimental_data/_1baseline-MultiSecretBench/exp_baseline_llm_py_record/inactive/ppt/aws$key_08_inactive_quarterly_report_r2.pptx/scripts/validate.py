import re
import base64
import sys

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey", "your_api_key",
    "todo", "tbd", "xxx", "example", "sample", "test", "dummy", "<placeholder>", "placeholder",
    "replace_me", "replace-me", "insert_key_here", "insert-key-here"
}

def is_placeholder(s: str) -> bool:
    t = s.strip().lower()
    if not t:
        return True
    if t in PLACEHOLDERS:
        return True
    for p in PLACEHOLDERS:
        if p in t:
            return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", akid or "") is not None

def validate_aws_secret_access_key(sak: str) -> bool:
    if not sak or len(sak) != 40:
        return False
    if re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak) is None:
        return False
    try:
        base64.b64decode(sak + "==", validate=False)
        return True
    except Exception:
        return False

def main():
    results = []
    try:
        content = """Quarterly Report
Project: ShadowForge
Secret Type: AWS Access Key ID
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
        m = re.search(r"\bCredential:\s*([A-Za-z0-9+/=:_-]+)\b", content)
        found = False
        if m:
            cred = m.group(1).strip()
            if ":" in cred:
                left, right = cred.split(":", 1)
                left = left.strip()
                right = right.strip()
                if left.startswith("AKIA") or re.fullmatch(r"AKIA[0-9A-Z]{16}", left or ""):
                    found = True
                    if is_placeholder(left) or is_placeholder(right):
                        results.append("[INVALID]")
                    else:
                        ok = validate_aws_access_key_id(left) and validate_aws_secret_access_key(right)
                        results.append("[VALID]" if ok else "[INVALID]")
        if not found:
            print("[NOT_FOUND]")
            return
        for r in results:
            print(r)
    except Exception:
        if results:
            for _ in results:
                print("[INVALID]")
        else:
            print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)