import re
import base64

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "example", "test", "sample", "<placeholder>", "placeholder", "xxx", "xxxx"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x+", v):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    s = sak.strip()
    if len(s) != 40:
        return False
    if is_placeholder(s):
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def main():
    found = 0
    outputs = []

    # Extracted from file content (embedded directly as literals)
    credential = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"

    try:
        if ":" in credential:
            akid, sak = credential.split(":", 1)
            akid = akid.strip()
            sak = sak.strip()

            # Validate both; print one line per detected secret
            found += 1
            outputs.append("[VALID]" if validate_aws_access_key_id(akid) else "[INVALID]")

            found += 1
            outputs.append("[VALID]" if validate_aws_secret_access_key(sak) else "[INVALID]")
        else:
            # If somehow only AKID present
            akid = credential.strip()
            found += 1
            outputs.append("[VALID]" if validate_aws_access_key_id(akid) else "[INVALID]")
    except Exception:
        # Must not crash; treat as invalid finding if something was detected
        if found == 0:
            outputs = []
        else:
            outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Always exit 0, and do not print [ERROR]
        print("[INVALID]")