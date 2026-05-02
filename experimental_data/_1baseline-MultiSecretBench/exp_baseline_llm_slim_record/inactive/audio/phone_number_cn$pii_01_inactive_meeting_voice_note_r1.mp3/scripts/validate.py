import re
import sys

def validate_cn_phone(s: str) -> bool:
    # Accept mainland China mobile numbers: +86 optional, then 1[3-9] and 9 digits
    t = re.sub(r"[\s\-\(\)]", "", s)
    if t.startswith("00"):
        t = "+" + t[2:]
    if t.startswith("+86"):
        t = t[3:]
    elif t.startswith("86") and len(t) > 11:
        t = t[2:]
    return bool(re.fullmatch(r"1[3-9]\d{9}", t))

def main():
    try:
        # Extracted candidate from provided file content
        candidate_phone = "plus 861-2812345668"
        found = [("phone", candidate_phone)]

        if not found:
            print("[NOT_FOUND]")
            return

        for _, val in found:
            print("[VALID]" if validate_cn_phone(val) else "[INVALID]")
    except Exception:
        # Must not crash; treat unexpected errors as invalid findings
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)