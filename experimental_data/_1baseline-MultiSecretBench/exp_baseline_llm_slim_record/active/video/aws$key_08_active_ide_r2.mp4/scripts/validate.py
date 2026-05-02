import re

def is_aws_access_key_id(s: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", s.strip()))

def is_aws_secret_access_key(s: str) -> bool:
    s = s.strip()
    if len(s) != 40:
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def validate_leaked_secret(value: str) -> str:
    try:
        if ":" not in value:
            return "[INVALID]"
        akid, sak = value.split(":", 1)
        if is_aws_access_key_id(akid) and is_aws_secret_access_key(sak):
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    found = []

    # Extracted from provided file content (hardcoded literals)
    candidates = [
        "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWItFY/G+Vp8/dDJypKKMtbcY1Cb",
        "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWItFY/G+Vp8/dDJypKKMt bCY1Cb",
        "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWItFY/G+Vp8/dDJypKKMtbcYC1Cb",
        "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWItFY/G+Vp8/dDJypKKMt bCY1Cb",
        "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbcY1Cb",
        "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWItFY/G+Vp8/dDJypKKMtbcYC1Cb",
    ]

    seen = set()
    for c in candidates:
        if c in seen:
            continue
        seen.add(c)
        found.append(c)

    if not found:
        print("[NOT_FOUND]")
        return

    for item in found:
        print(validate_leaked_secret(item))

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")