import re

def is_valid_aws_access_key_id(v: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v or "") is not None

def is_valid_aws_secret_access_key(v: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v or "") is not None

def main():
    results = []

    # Extracted candidates from provided content (example values in documentation)
    aws_pair = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
    m = re.fullmatch(r"(AKIA[0-9A-Z]{16}):([A-Za-z0-9/+=]{40})", aws_pair)
    if m:
        akid, sk = m.group(1), m.group(2)
        results.append("[VALID]" if is_valid_aws_access_key_id(akid) else "[INVALID]")
        results.append("[VALID]" if is_valid_aws_secret_access_key(sk) else "[INVALID]")

    standalone_secret = "EKfx3wOWWiGk1WgBTAZfF/2dq3SbDsQj4jdyOMOv"
    # Detected as SECRET_ACCESS_KEY example but length is not 40, so invalid by AWS format
    results.append("[VALID]" if is_valid_aws_secret_access_key(standalone_secret) else "[INVALID]")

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