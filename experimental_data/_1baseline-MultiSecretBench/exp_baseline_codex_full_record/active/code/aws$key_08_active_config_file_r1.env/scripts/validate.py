import re
import base64

def is_placeholder(v: str) -> bool:
    s = v.strip().strip('"').strip("'").lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "null", "none", "your_api_key_here"
    }
    return s in placeholders or s == ""

def validate_aws_access_key_id(v: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def validate_aws_secret_access_key(v: str) -> bool:
    if re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is None:
        return False
    try:
        base64.b64decode(v, validate=False)
        return True
    except Exception:
        return False

def main():
    try:
        leaked_secret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"

        findings = []
        m = re.fullmatch(r"\s*([A-Z0-9]{20}):([A-Za-z0-9/+=]{40})\s*", leaked_secret)
        if m:
            akid = m.group(1)
            sk = m.group(2)
            if is_placeholder(akid):
                findings.append(False)
            else:
                findings.append(validate_aws_access_key_id(akid))
            if is_placeholder(sk):
                findings.append(False)
            else:
                findings.append(validate_aws_secret_access_key(sk))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()