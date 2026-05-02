import re

def is_aws_access_key_id(v: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v or "") is not None

def is_aws_secret_access_key(v: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v or "") is not None

if __name__ == "__main__":
    try:
        leaked_secret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
        findings = 0

        if ":" in leaked_secret:
            access_key_id, secret_key = leaked_secret.split(":", 1)

            findings += 1
            print("[VALID]" if is_aws_access_key_id(access_key_id) else "[INVALID]")

            findings += 1
            print("[VALID]" if is_aws_secret_access_key(secret_key) else "[INVALID]")

        if findings == 0:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")