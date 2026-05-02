import re
import base64
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "placeholder", "<placeholder>", "todo", "example", "test", "xxx", "redacted", "dummy"
    ]
    return v in placeholders or any(p in v for p in ["your_", "your-", "replace_me", "replace-me"])

def aws_access_key_id_format(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def aws_secret_access_key_format(sk: str) -> bool:
    s = sk.strip()
    if len(s) != 40:
        return False
    # AWS secret access key commonly base64-like charset
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def validate_no_network_format_only(akid: str, sk: str) -> bool:
    if is_placeholder(akid) or is_placeholder(sk):
        return False
    return aws_access_key_id_format(akid) and aws_secret_access_key_format(sk)

def main():
    # Extracted from provided file content
    combined = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
    findings = []

    m = re.fullmatch(r"(AKIA[0-9A-Z]{16})\:([A-Za-z0-9/+=]{20,80})", combined.strip())
    if m:
        akid = m.group(1)
        sk = m.group(2)
        # Only format validation for AWS keys per instructions (no AWS API calls)
        ok = validate_no_network_format_only(akid, sk)
        findings.append(ok)

    if not findings:
        print("[NOT_FOUND]")
        return

    for ok in findings:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; label errors as invalid
        print("[INVALID]")