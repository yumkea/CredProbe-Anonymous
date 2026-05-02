import re
import base64
import sys

CONTENT = """Quarterly Report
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

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
    "todo", "tbd", "xxx", "example", "test", "<placeholder>", "placeholder", "dummy"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if any(p in v for p in ["your_", "replace", "insert_", "put_", "paste_", "enter_"]):
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def valid_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def valid_aws_secret_access_key(sak: str) -> bool:
    sak = sak.strip()
    if len(sak) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak):
        return False
    try:
        base64.b64decode(sak + "==", validate=False)
    except Exception:
        return False
    return True

def extract_credential_pair(text: str):
    m = re.search(r"\bCredential:\s*([^\s:]{5,}):([^\s]{8,})\b", text)
    if not m:
        return None
    return m.group(1), m.group(2)

def main():
    outputs = []
    try:
        pair = extract_credential_pair(CONTENT)
        if pair:
            akid, sak = pair
            if is_placeholder(akid) or is_placeholder(sak):
                outputs.append("[INVALID]")
                outputs.append("[INVALID]")
            else:
                outputs.append("[VALID]" if valid_aws_access_key_id(akid) else "[INVALID]")
                outputs.append("[VALID]" if valid_aws_secret_access_key(sak) else "[INVALID]")

        if not outputs:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)
    except Exception:
        # Must not crash; on unexpected error, mark as invalid if anything was found, else not found.
        try:
            if outputs:
                for _ in outputs:
                    print("[INVALID]")
            else:
                print("[NOT_FOUND]")
        except Exception:
            # Last-resort: ensure exit code 0 without printing pipeline-reserved labels.
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)