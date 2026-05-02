import re

def is_valid_cn_phone(text):
    digits = re.sub(r"\D", "", text)
    if digits.startswith("86") and len(digits) == 13:
        digits = digits[2:]
    elif digits.startswith("086") and len(digits) == 14:
        digits = digits[3:]
    if len(digits) != 11:
        return False
    return re.match(r"^1[3-9]\d{9}$", digits) is not None

def main():
    try:
        content = "Leaving a quick voice note before the handoff call. The China phone number we need to verify for this sprint is plus 861-2812345668. Please confirm the value matches and mark it as inactive in the tracker."
        found = False

        phone_candidates = re.findall(r"(?:\+?\d[\d\-\s]{7,}\d)", content)
        for cand in phone_candidates:
            normalized = re.sub(r"\s+", "", cand)
            if any(ch.isdigit() for ch in normalized):
                found = True
                if is_valid_cn_phone(normalized):
                    print("[VALID]")
                else:
                    print("[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()