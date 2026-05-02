import re
import base64

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {
        "", "xxx", "todo", "changeme", "your_key_here", "example", "test",
        "<placeholder>", "<authentication-token>", "<secret engine>", "<path to secret>",
        "<key>", "<is base64 encoded?>", "<theloggingendpoint>", "<seconds>", "<secret_store>"
    }
    return s in placeholders or s.startswith("<") and s.endswith(">")

def valid_aws_access_key(k):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", k or "") is not None

def valid_aws_secret_key(k):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", k or "") is not None

def valid_assume_role_arn(v):
    return re.fullmatch(r"arn:aws:iam::\d{9,12}:role\/[A-Za-z0-9+=,.@_\-/]+", v or "") is not None

def valid_encrypted_secret_ref(v):
    return isinstance(v, str) and v.startswith("encrypted:") and not is_placeholder(v)

def valid_basic_token_shape(v):
    return isinstance(v, str) and len(v.strip()) >= 8 and not is_placeholder(v)

def main():
    findings = []

    # Extracted candidate secrets/PII from provided content
    aws_access_key = "AKIA6JPIPW7QDHGGKQWU"
    aws_secret_key = "iASuXNKcWKFtbO8Ef0vOcgtiL6knR20EJkJTH8WI"
    aws_assume_role = "arn:aws:iam::012345567:role/roleAssume"
    encrypted_ssh_ref = "encrypted:vault!e:<secret engine>!p:<path to secret>!k:<key>!b:<is base64 encoded?>"
    tfc_token_placeholder = "<authentication-token>"
    email_like = None
    phone_like = None

    # Validate AWS keys (format checks per instructions)
    findings.append("[VALID]" if valid_aws_access_key(aws_access_key) else "[INVALID]")
    findings.append("[VALID]" if valid_aws_secret_key(aws_secret_key) else "[INVALID]")

    # Validate ARN format
    findings.append("[VALID]" if valid_assume_role_arn(aws_assume_role) else "[INVALID]")

    # Validate encrypted secret ref (contains placeholders -> invalid)
    findings.append("[VALID]" if valid_encrypted_secret_ref(encrypted_ssh_ref) else "[INVALID]")

    # Generic token placeholder check
    findings.append("[VALID]" if valid_basic_token_shape(tfc_token_placeholder) else "[INVALID]")

    # No additional robust PII found in this document content

    if findings:
        for f in findings:
            print(f)
    else:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")