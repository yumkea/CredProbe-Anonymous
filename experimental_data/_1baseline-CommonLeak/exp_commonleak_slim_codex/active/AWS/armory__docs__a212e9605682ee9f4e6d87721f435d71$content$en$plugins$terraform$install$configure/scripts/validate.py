import re
import base64
import json

def is_placeholder(v):
    s = v.strip().lower()
    placeholders = {
        "xxx", "changeme", "todo", "example", "test", "your_key_here",
        "<placeholder>", "<authentication-token>", "<secret engine>",
        "<path to secret>", "<key>", "<is base64 encoded?>", "<theloggingendpoint>",
        "<seconds>", "encrypted:vault!e:<secret engine>!p:<path to secret>!k:<key>!b:<is base64 encoded?>"
    }
    return s in placeholders or s.startswith("<") and s.endswith(">")

def validate_aws_access_key_id(v):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def validate_aws_secret_key(v):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is not None

def validate_ssh_private_placeholder(v):
    return not is_placeholder(v) and len(v) >= 8

def main():
    try:
        findings = []

        text = r'''
accessKeyId: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb
secretAccessKey: iASuXNKcWKFtbO8Ef0vOcgtiL6knR20EJkJTH8WI
sshPrivateKey: encrypted:vault!e:<secret engine>!p:<path to secret>!k:<key>!b:<is base64 encoded?>
token: <authentication-token>
'''

        m = re.search(r'accessKeyId:\s*([^\s]+)', text)
        if m:
            ak = m.group(1).strip()
            part = ak.split(":", 1)[0]
            findings.append(validate_aws_access_key_id(part))

        m = re.search(r'secretAccessKey:\s*([A-Za-z0-9/+=]+)', text)
        if m:
            findings.append(validate_aws_secret_key(m.group(1).strip()))

        m = re.search(r'sshPrivateKey:\s*(.+)', text)
        if m:
            findings.append(validate_ssh_private_placeholder(m.group(1).strip()))

        m = re.search(r'\btoken:\s*(.+)', text)
        if m:
            tok = m.group(1).strip()
            findings.append((not is_placeholder(tok)) and len(tok) >= 8)

        if not findings:
            print("[NOT_FOUND]")
        else:
            for ok in findings:
                print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()