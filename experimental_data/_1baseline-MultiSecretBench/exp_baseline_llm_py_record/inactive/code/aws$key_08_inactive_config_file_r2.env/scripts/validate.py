import re
import base64
import sys

CONTENT = """APP_NAME=shadowforge
SECRET_TYPE="AWS Access Key ID"
SECRET_STATUS="inactive"
LEAKED_SECRET="AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
    "todo", "tbd", "xxx", "example", "sample", "test", "<placeholder>", "placeholder",
    "replace_me", "replace", "dummy", "null", "none"
}

def is_placeholder(v: str) -> bool:
    s = v.strip().strip('"').strip("'").lower()
    if not s:
        return True
    if s in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", s):
        return True
    if "your_" in s and "key" in s:
        return True
    return False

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

def extract_env_value(key: str, text: str):
    m = re.search(r'(?m)^\s*' + re.escape(key) + r'\s*=\s*(.+?)\s*$', text)
    if not m:
        return None
    v = m.group(1).strip()
    if (len(v) >= 2) and ((v[0] == v[-1] == '"') or (v[0] == v[-1] == "'")):
        v = v[1:-1]
    return v

def main():
    try:
        findings = []

        leaked = extract_env_value("LEAKED_SECRET", CONTENT)
        if leaked:
            leaked = leaked.strip()
            if ":" in leaked:
                akid, sak = leaked.split(":", 1)
                if not is_placeholder(akid):
                    findings.append(("aws_access_key_id", akid))
                if not is_placeholder(sak):
                    findings.append(("aws_secret_access_key", sak))
            else:
                if not is_placeholder(leaked):
                    findings.append(("generic_secret", leaked))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in findings:
            try:
                if kind == "aws_access_key_id":
                    sys.stdout.write("[VALID]\n" if valid_aws_access_key_id(value) else "[INVALID]\n")
                elif kind == "aws_secret_access_key":
                    sys.stdout.write("[VALID]\n" if valid_aws_secret_access_key(value) else "[INVALID]\n")
                else:
                    v = value.strip()
                    if is_placeholder(v) or len(v) < 8:
                        sys.stdout.write("[INVALID]\n")
                    else:
                        sys.stdout.write("[VALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()