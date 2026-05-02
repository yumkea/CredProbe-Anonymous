import re
import base64

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example",
        "test", "<authentication-token>", "<secret engine>", "<path to secret>",
        "<key>", "<is base64 encoded?>", "<theloggingendpoint>", "<seconds>", "..."
    }
    return s in placeholders or s.startswith("<") and s.endswith(">")

def validate_aws_access_key_id(v: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def validate_aws_secret_access_key(v: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is not None

def validate_ssh_encrypted_ref(v: str) -> bool:
    if is_placeholder(v):
        return False
    return v.startswith("encrypted:") and len(v) >= 12

def main():
    results = []

    # Extracted candidates from provided content
    aws_access_key_candidate = "AKIA6JPIPW7QDHGGKQWU"
    aws_secret_key_candidate = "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"
    ssh_private_key_ref = "encrypted:vault!e:<secret engine>!p:<path to secret>!k:<key>!b:<is base64 encoded?>"
    tfc_token_placeholder = "<authentication-token>"

    # AWS Access Key ID (format validation only per instructions)
    results.append("[VALID]" if validate_aws_access_key_id(aws_access_key_candidate) else "[INVALID]")

    # AWS Secret Access Key (format validation only per instructions)
    results.append("[VALID]" if validate_aws_secret_access_key(aws_secret_key_candidate) else "[INVALID]")

    # Generic secret-like token placeholder in docs
    results.append("[INVALID]" if is_placeholder(tfc_token_placeholder) else "[VALID]")

    # SSH secret reference placeholder string
    results.append("[INVALID]" if not validate_ssh_encrypted_ref(ssh_private_key_ref) else "[VALID]")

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