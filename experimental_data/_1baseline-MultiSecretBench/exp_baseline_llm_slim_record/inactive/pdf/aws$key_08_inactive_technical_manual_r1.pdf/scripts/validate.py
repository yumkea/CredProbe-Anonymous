import re, base64, sys

PLACEHOLDERS = {
    "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
    "todo", "tbd", "placeholder", "<placeholder>", "example", "test", "dummy", "sample"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    if v in PLACEHOLDERS:
        return True
    for p in PLACEHOLDERS:
        if p in v:
            return True
    return False

def validate_aws_access_key_id(a: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", a.strip()))

def validate_aws_secret_access_key(s: str) -> bool:
    s = s.strip()
    if len(s) != 40:
        return False
    try:
        base64.b64decode(s + "==", validate=True)
        return True
    except Exception:
        return False

def main():
    outputs = []
    try:
        # Extracted from provided file content
        combined = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
        if combined and ":" in combined:
            akid, sak = combined.split(":", 1)
            if validate_aws_access_key_id(akid) and not is_placeholder(akid):
                outputs.append("[VALID]")
            else:
                outputs.append("[INVALID]")

            if validate_aws_secret_access_key(sak) and not is_placeholder(sak) and len(sak.strip()) >= 8:
                outputs.append("[VALID]")
            else:
                outputs.append("[INVALID]")
    except Exception:
        # Must not crash; emit INVALID if something unexpected happens
        outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            sys.stdout.write(line + "\n")

if __name__ == "__main__":
    main()