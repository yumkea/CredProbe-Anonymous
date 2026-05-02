import re
import sys

PLACEHOLDERS = {
    "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme", "change_me",
    "todo", "tbd", "placeholder", "<placeholder>", "example", "test", "dummy", "sample"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if v in PLACEHOLDERS:
        return True
    for p in PLACEHOLDERS:
        if p in v:
            return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid))

def validate_aws_secret_access_key(sak: str) -> bool:
    # AWS secret access key is 40 chars, typically base64-like charset including / and +
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak))

def validate_compound_aws(leaked: str) -> bool:
    if is_placeholder(leaked):
        return False
    if ":" not in leaked:
        return False
    left, right = leaked.split(":", 1)
    left = left.strip()
    right = right.strip()
    # Strict: no whitespace in either component
    if re.search(r"\s", left) or re.search(r"\s", right):
        return False
    return validate_aws_access_key_id(left) and validate_aws_secret_access_key(right)

def main():
    try:
        candidates = [
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWItFY/G+Vp8/dDJypKKMtbcY1Cb",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWItFY/G+Vp8/dDJypKKMt bCY1Cb",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWItFY/G+Vp8/dDJypKKMtbcYC1Cb",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWItFY/G+Vp8/dDJypKKMt bCY1Cb",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbcY1Cb",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWItFY/G+Vp8/dDJypKKMtbcYC1Cb",
        ]

        found_any = False
        for c in candidates:
            found_any = True
            if validate_compound_aws(c):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; on any unexpected error, treat as invalid finding.
        # If nothing was found, still must print NOT_FOUND, but candidates are hardcoded above.
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()