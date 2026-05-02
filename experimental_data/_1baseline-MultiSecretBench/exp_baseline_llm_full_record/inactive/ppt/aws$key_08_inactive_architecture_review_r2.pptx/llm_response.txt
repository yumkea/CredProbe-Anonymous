import re
import base64

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key", "your_api_key_here",
    "todo", "tbd", "xxx", "xxxx", "example", "test", "<placeholder>", "placeholder", "replace_me",
    "REPLACE_ME"
}

def is_placeholder(s: str) -> bool:
    t = s.strip().strip('"').strip("'")
    if not t:
        return True
    low = t.lower()
    if low in PLACEHOLDERS:
        return True
    if "your_" in low or "replace" in low or "placeholder" in low:
        return True
    if re.fullmatch(r"x{3,}", low):
        return True
    return False

def valid_aws_access_key_id(key: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", key.strip()))

def valid_aws_secret_access_key(secret: str) -> bool:
    s = secret.strip()
    if len(s) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    try:
        base64.b64decode(s + "==", validate=False)
    except Exception:
        return False
    return True

def main():
    findings = []

    # Embedded from provided file content:
    credential_snapshot = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
    if credential_snapshot and ":" in credential_snapshot:
        akid, sak = credential_snapshot.split(":", 1)
        akid = akid.strip()
        sak = sak.strip()

        if akid:
            if is_placeholder(akid):
                findings.append(False)
            else:
                findings.append(valid_aws_access_key_id(akid))

        if sak:
            if is_placeholder(sak):
                findings.append(False)
            else:
                findings.append(valid_aws_secret_access_key(sak))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ok in findings:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; report invalid for any unexpected failure.
        print("[INVALID]")