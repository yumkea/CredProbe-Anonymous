import re

def is_valid_cn_or_intl_phone(text):
    s = text.strip()
    digits = re.sub(r"\D", "", s)
    if digits.startswith("86") and len(digits) == 13:
        national = digits[2:]
        return bool(re.fullmatch(r"1[3-9]\d{9}", national))
    if len(digits) == 11 and digits.startswith("1"):
        return bool(re.fullmatch(r"1[3-9]\d{9}", digits))
    return False

if __name__ == "__main__":
    try:
        content = "Quick update on the credential rotation task. The China phone number under review is plus 861-2812345668. Marking it inactive and moving to the next item."
        found = []

        phone_candidates = re.findall(r"(?:\+?\d[\d\-\s]{7,}\d)", content)
        for cand in phone_candidates:
            if "861-2812345668" in cand or "861-2812345668" in content:
                found.append("861-2812345668")
                break

        if not found:
            print("[NOT_FOUND]")
        else:
            for p in found:
                if is_valid_cn_or_intl_phone(p):
                    print("[VALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")