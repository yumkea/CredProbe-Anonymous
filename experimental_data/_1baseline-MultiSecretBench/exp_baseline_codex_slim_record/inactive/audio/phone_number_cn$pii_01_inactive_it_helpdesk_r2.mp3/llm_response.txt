import re

def is_valid_cn_or_international_phone(text_num: str) -> bool:
    digits = re.sub(r"\D", "", text_num)
    if digits.startswith("86") and len(digits) == 13:
        mobile = digits[2:]
        return re.fullmatch(r"1[3-9]\d{9}", mobile) is not None
    if text_num.startswith("+") and 8 <= len(digits) <= 15:
        return True
    return False

if __name__ == "__main__":
    try:
        content = "Hi, you have reached the IT support line. For ticket resolution, the China phone number has been set to plus 8612812345668. Current classification in the portal is inactive. Please rotate after confirming."
        findings = []

        # Detect explicit China/international phone pattern in provided text
        m = re.search(r"plus\s*(\d{11,15})", content, re.IGNORECASE)
        if m:
            findings.append(m.group(1))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for num in findings:
                print("[VALID]" if is_valid_cn_or_international_phone(num) else "[INVALID]")
    except Exception:
        print("[INVALID]")