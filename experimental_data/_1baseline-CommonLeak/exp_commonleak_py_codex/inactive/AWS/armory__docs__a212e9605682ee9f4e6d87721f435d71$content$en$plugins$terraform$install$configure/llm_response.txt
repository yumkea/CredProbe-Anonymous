import re
import base64

def is_placeholder(v):
    s = v.strip().lower()
    placeholders = {
        "xxx", "todo", "changeme", "your_key_here", "example", "test",
        "<placeholder>", "<authentication-token>", "<key>", "<secret engine>",
        "<path to secret>", "<is base64 encoded?>", "<theloggingendpoint>", "<seconds>"
    }
    return s in placeholders or s.startswith("<") and s.endswith(">")

def validate_aws_access_key(k):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", k) is not None

def validate_aws_secret_key(k):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", k) is not None

def validate_generic_secret(v):
    if not v or is_placeholder(v):
        return False
    return len(v.strip()) >= 8

def validate_url_basic(u):
    return re.fullmatch(r"https?://[^\s]+", u) is not None

def main():
    results = []

    aws_access_key = "AKIA6JPIPW7QDHGGKQWU"
    aws_secret_key = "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"
    fiat_url = "https://spin-fiat:7003"
    ssh_private_ref = "encrypted:vault!e:<secret engine>!p:<path to secret>!k:<key>!b:<is base64 encoded?>"
    tfc_token = "<authentication-token>"

    results.append("[VALID]" if validate_aws_access_key(aws_access_key) else "[INVALID]")
    results.append("[VALID]" if validate_aws_secret_key(aws_secret_key) else "[INVALID]")
    results.append("[VALID]" if validate_url_basic(fiat_url) else "[INVALID]")

    results.append("[INVALID]" if is_placeholder(ssh_private_ref) or "<" in ssh_private_ref else "[VALID]")
    results.append("[INVALID]" if is_placeholder(tfc_token) else "[VALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")