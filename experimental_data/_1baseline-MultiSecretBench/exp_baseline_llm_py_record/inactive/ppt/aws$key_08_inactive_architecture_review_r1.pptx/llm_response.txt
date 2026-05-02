import re
import base64
import sys

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourapikeyhere",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "sample", "dummy", "redacted", "n/a", "na", "null", "none"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    v = sak.strip()
    if len(v) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", v):
        return False
    try:
        base64.b64decode(v.encode("ascii"), validate=True)
        return True
    except Exception:
        return False

def main():
    found_any = False
    outputs = []

    # Embedded credential snapshot from provided file content
    embedded = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
    if embedded and embedded.strip():
        parts = embedded.split(":", 1)
        if len(parts) == 2:
            akid, sak = parts[0].strip(), parts[1].strip()
            if not is_placeholder(akid):
                found_any = True
                outputs.append("[VALID]" if validate_aws_access_key_id(akid) else "[INVALID]")
            if not is_placeholder(sak):
                found_any = True
                outputs.append("[VALID]" if validate_aws_secret_access_key(sak) else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            sys.stdout.write(line + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")