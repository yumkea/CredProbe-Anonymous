import re

def validate_aws_access_key_id(key: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", key.strip()))

def validate_aws_secret_access_key(secret: str) -> bool:
    s = secret.strip()
    if " " in s or "\t" in s or "\n" in s or "\r" in s:
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def main():
    found_any = False

    leaked_secrets = [
        "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWItFY/G+Vp8/dDJypKKMtbcY1Cb",
        "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWItFY/G+Vp8/dDJypKKMt bCY1Cb",
        "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWItFY/G+Vp8/dDJypKKMtbcYC1Cb",
        "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWItFY/G+Vp8/dDJypKKMt bCY1Cb",
        "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbcY1Cb",
        "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWItFY/G+Vp8/dDJypKKMtbcYC1Cb",
    ]

    seen = set()
    for item in leaked_secrets:
        if item in seen:
            continue
        seen.add(item)
        found_any = True
        try:
            if ":" not in item:
                print("[INVALID]")
                continue
            akid, sak = item.split(":", 1)
            if validate_aws_access_key_id(akid) and validate_aws_secret_access_key(sak):
                print("[VALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")