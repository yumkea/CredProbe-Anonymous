import re

def is_placeholder(v):
    s = v.strip().lower()
    placeholders = {
        "xxx", "changeme", "todo", "example", "test", "your_key_here",
        "<authentication-token>", "<secret engine>", "<path to secret>",
        "<key>", "<is base64 encoded?>", "<theloggingendpoint>", "<seconds>",
        "<placeholder>"
    }
    if s in placeholders:
        return True
    if s.startswith("<") and s.endswith(">"):
        return True
    return False

def validate_aws_access_key_id(v):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def validate_aws_secret(v):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is not None

def main():
    results = []

    access_key_id = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
    secret_access_key = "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"
    tfc_token = "<authentication-token>"

    if access_key_id:
        results.append("[VALID]" if validate_aws_access_key_id(access_key_id) else "[INVALID]")

    if secret_access_key:
        if is_placeholder(secret_access_key):
            results.append("[INVALID]")
        else:
            results.append("[VALID]" if validate_aws_secret(secret_access_key) else "[INVALID]")

    if tfc_token:
        if is_placeholder(tfc_token):
            results.append("[INVALID]")
        else:
            results.append("[VALID]" if len(tfc_token) >= 8 else "[INVALID]")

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