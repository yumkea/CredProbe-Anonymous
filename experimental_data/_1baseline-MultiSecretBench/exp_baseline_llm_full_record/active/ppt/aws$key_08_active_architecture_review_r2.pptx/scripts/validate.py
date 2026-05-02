import re
import base64
import sys

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey", "your api key",
        "todo", "tbd", "example", "sample", "test", "xxx", "redacted", "<placeholder>", "placeholder",
        "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", akid) is not None

def validate_aws_secret_access_key(sak: str) -> bool:
    if len(sak) != 40:
        return False
    if re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak) is None:
        return False
    try:
        base64.b64decode(sak + "==", validate=True)
        return True
    except Exception:
        return True

def main():
    try:
        text = """Architecture Review
Project: ShadowForge
Secret Type: AWS Access Key ID
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
        found = []

        m = re.search(r"Credential:\s*([A-Za-z0-9+/=_-]+)", text)
        if m:
            cred = m.group(1).strip()
            if ":" in cred:
                parts = cred.split(":", 1)
                akid = parts[0].strip()
                sak = parts[1].strip()
                found.append(("aws_access_key_id", akid))
                found.append(("aws_secret_access_key", sak))
            else:
                found.append(("unknown_credential", cred))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if not val or is_placeholder(val):
                print("[INVALID]")
                continue

            if typ == "aws_access_key_id":
                print("[VALID]" if validate_aws_access_key_id(val) else "[INVALID]")
            elif typ == "aws_secret_access_key":
                print("[VALID]" if validate_aws_secret_access_key(val) else "[INVALID]")
            else:
                print("[VALID]" if len(val.strip()) >= 8 else "[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)