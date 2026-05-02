import re
import base64

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourapikeyhere",
        "todo", "tbd", "xxx", "xxxxx", "example", "test", "<placeholder>", "placeholder",
        "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    akid = akid.strip()
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid))

def validate_aws_secret_access_key(sak: str) -> bool:
    sak = sak.strip()
    if len(sak) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9+/]{40}", sak):
        return False
    try:
        base64.b64decode(sak + "==", validate=True)
        return True
    except Exception:
        return False

def main():
    try:
        file_text = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="AWS Access Key ID"
SECRET_STATUS="inactive"
LEAKED_SECRET="AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""

        findings = []

        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', file_text)
        if m:
            leaked = m.group(1).strip()
            if ":" in leaked:
                left, right = leaked.split(":", 1)
                akid = left.strip()
                sak = right.strip()

                if validate_aws_access_key_id(akid) and not is_placeholder(akid):
                    findings.append(True)
                else:
                    findings.append(False)

                if validate_aws_secret_access_key(sak) and not is_placeholder(sak):
                    findings.append(True)
                else:
                    findings.append(False)

        if not findings:
            print("[NOT_FOUND]")
            return

        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()