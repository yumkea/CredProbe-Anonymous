import re

def is_aws_access_key_id(v: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def is_aws_secret_access_key(v: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is not None

def main():
    results = []
    try:
        text = "Please confirm this AWS Access Key ID matches the runbook exactly: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"

        m = re.search(r"(AKIA[0-9A-Z]{16}):([A-Za-z0-9/+=]{40})", text)
        if m:
            akid = m.group(1)
            sak = m.group(2)
            results.append("[VALID]" if is_aws_access_key_id(akid) else "[INVALID]")
            results.append("[VALID]" if is_aws_secret_access_key(sak) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()