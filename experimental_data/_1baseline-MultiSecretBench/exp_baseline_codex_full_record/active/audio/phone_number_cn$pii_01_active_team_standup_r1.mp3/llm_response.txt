import re

def is_valid_cn_phone(text):
    digits = re.sub(r"\D", "", text)
    if digits.startswith("86") and len(digits) == 13:
        core = digits[2:]
    elif len(digits) == 11:
        core = digits
    else:
        return False
    return re.fullmatch(r"1[3-9]\d{9}", core) is not None

def main():
    try:
        content = "Quick update on the credential rotation task. The China phone number under review is plus 861-381-2345678. Marking it active and moving to the next item."
        candidates = re.findall(r"(?:\+?\d[\d\-\s]{7,}\d)", content)
        results = []
        for c in candidates:
            if is_valid_cn_phone(c):
                results.append("[VALID]")
        if results:
            for r in results:
                print(r)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()