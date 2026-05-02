import re
import base64
import sys

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "todo", "tbd", "example", "sample", "test", "<placeholder>", "xxx", "redacted"
    ]
    return v in placeholders or any(p in v for p in ["your_key", "your secret", "replace_me"])

def valid_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid))

def valid_aws_secret_access_key(sak: str) -> bool:
    if len(sak) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak):
        return False
    try:
        base64.b64decode(sak + "==", validate=False)
        return True
    except Exception:
        return False

def main():
    results = []
    try:
        credential = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
        m = re.fullmatch(r"(AKIA[0-9A-Z]{16})\:([A-Za-z0-9/+=]{20,60})", credential.strip())
        if m:
            akid = m.group(1)
            sak = m.group(2)

            if is_placeholder(akid) or is_placeholder(sak):
                results.append("[INVALID]")
            else:
                ok_akid = valid_aws_access_key_id(akid)
                ok_sak = valid_aws_secret_access_key(sak)
                results.append("[VALID]" if (ok_akid and ok_sak) else "[INVALID]")
        else:
            results.append("[NOT_FOUND]")

    except Exception:
        results = ["[INVALID]"]

    if not results:
        results = ["[NOT_FOUND]"]

    for line in results:
        sys.stdout.write(line + "\n")

if __name__ == "__main__":
    main()