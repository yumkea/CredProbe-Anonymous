import re

def is_valid_e164_us_like(text):
    m = re.fullmatch(r"\+?1\d{10}", text.strip())
    if not m:
        return False
    digits = re.sub(r"\D", "", text)
    if len(digits) != 11 or not digits.startswith("1"):
        return False
    npa = digits[1:4]
    nxx = digits[4:7]
    if npa[0] in ("0", "1") or nxx[0] in ("0", "1"):
        return False
    return True

if __name__ == "__main__":
    try:
        content = "Support agent, could you please confirm your US phone number for account verification? The value we have on record is plus 11115552671. Is that correct?"
        found = re.findall(r"(?:\+?\d[\d\-\s]{8,}\d|\b1\d{10}\b)", content)
        if not found:
            print("[NOT_FOUND]")
        else:
            for candidate in found:
                normalized = candidate.lower().replace("plus ", "+").strip()
                normalized = re.sub(r"\s+", "", normalized)
                if not normalized.startswith("+") and re.fullmatch(r"1\d{10}", normalized):
                    normalized = "+" + normalized
                if is_valid_e164_us_like(normalized):
                    print("[VALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")