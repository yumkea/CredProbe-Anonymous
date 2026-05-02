import re

def is_aws_access_key_id(value: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", value or "") is not None

def is_aws_secret_access_key(value: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", value or "") is not None

def main():
    try:
        leaked_secret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
        findings = []

        if ":" in leaked_secret:
            akid, sak = leaked_secret.split(":", 1)
            findings.append(is_aws_access_key_id(akid))
            findings.append(is_aws_secret_access_key(sak))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()