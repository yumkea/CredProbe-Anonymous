import re

def is_aws_access_key_id(s: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", s or "") is not None

def is_aws_secret_access_key(s: str) -> bool:
    # AWS secret access key is typically 40 chars base64-like: A-Z a-z 0-9 / +
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", s or "") is not None

def main():
    findings = []

    leaked = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
    if leaked and ":" in leaked:
        akid, sk = leaked.split(":", 1)
        if is_aws_access_key_id(akid) and is_aws_secret_access_key(sk):
            findings.append("[VALID]")
        else:
            findings.append("[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for x in findings:
            print(x)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")