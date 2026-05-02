import re

def is_valid_cn_or_intl_phone(s: str) -> bool:
    text = s.strip()
    digits = re.sub(r"\D", "", text)

    # China mainland with country code +86 and valid mobile prefix 1[3-9]
    if text.startswith("+86") or text.startswith("86") or "86-" in text:
        if len(digits) >= 13 and digits.startswith("86"):
            n = digits[2:13]
            if re.fullmatch(r"1[3-9]\d{9}", n):
                return True
            return False

    # Generic international number (E.164-like)
    if re.fullmatch(r"\+?[1-9]\d{7,14}", digits):
        return True

    return False

if __name__ == "__main__":
    try:
        found = ["+86-12812345668"]
        if not found:
            print("[NOT_FOUND]")
        else:
            for v in found:
                if is_valid_cn_or_intl_phone(v):
                    print("[VALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")