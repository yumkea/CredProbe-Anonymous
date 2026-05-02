import re
import base64

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo", "tbd",
        "<placeholder>", "placeholder", "example", "sample", "test", "xxx", "redacted"
    ]
    return v in placeholders or any(p in v for p in ["your_", "replace_me", "insert_", "dummy"])

def valid_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def valid_aws_secret_access_key(sak: str) -> bool:
    s = sak.strip()
    if len(s) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    try:
        base64.b64decode(s + "==", validate=False)
        return True
    except Exception:
        return False

def main():
    findings = []

    # Embedded from provided file content
    combined = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
    if ":" in combined:
        akid, sak = combined.split(":", 1)
        akid = akid.strip()
        sak = sak.strip()

        if valid_aws_access_key_id(akid) and not is_placeholder(akid):
            findings.append(True)
        else:
            findings.append(False)

        if valid_aws_secret_access_key(sak) and not is_placeholder(sak):
            findings.append(True)
        else:
            findings.append(False)

    if not findings:
        print("[NOT_FOUND]")
        return

    for ok in findings:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid validation result
        print("[INVALID]")