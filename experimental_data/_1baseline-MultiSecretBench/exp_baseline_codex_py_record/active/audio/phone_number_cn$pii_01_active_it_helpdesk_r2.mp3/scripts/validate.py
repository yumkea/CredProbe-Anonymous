import re

def is_valid_cn_phone(num: str) -> bool:
    digits = re.sub(r"\D", "", num)
    if digits.startswith("86") and len(digits) == 13:
        core = digits[2:]
    elif len(digits) == 11:
        core = digits
    else:
        return False
    return re.fullmatch(r"1[3-9]\d{9}", core) is not None

def main():
    try:
        text = "Hi, you have reached the IT support line. For ticket resolution, the China phone number has been set to plus 861-3812345678. Current classification in the portal is active. Please rotate after confirming."
        found = []

        for m in re.finditer(r"(?:\+?\s*86[-\s]?)?1[3-9]\d[-\s]?\d{4}[-\s]?\d{4}", text):
            found.append(m.group(0))

        if not found:
            print("[NOT_FOUND]")
            return

        for v in found:
            print("[VALID]" if is_valid_cn_phone(v) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()