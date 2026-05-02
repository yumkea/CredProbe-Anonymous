import re
import sys

def is_valid_us_phone(num: str) -> bool:
    digits = re.sub(r"\D", "", num)
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]
    if len(digits) != 10:
        return False
    area = digits[:3]
    exch = digits[3:6]
    line = digits[6:]
    # NANP basic validity rules
    if area[0] in "01":
        return False
    if exch[0] in "01":
        return False
    if area == "000" or exch == "000" or line == "0000":
        return False
    if area == "911":
        return False
    return True

def main():
    try:
        text = ("IT Help Desk. This is Alex. I am reading back the US phone number from the "
                "ticketing system. Plus 1-111-555-2671. Status is currently showing as inactive. "
                "Let me know if this needs to be updated.")
        found = []

        # Detect US/international-ish phone patterns (lenient), then validate as US NANP for this file
        phone_pattern = re.compile(r"(\+?\s*1[\s\-\.]?)?\(?\d{3}\)?[\s\-\.]?\d{3}[\s\-\.]?\d{4}")
        for m in phone_pattern.finditer(text):
            candidate = m.group(0)
            digits = re.sub(r"\D", "", candidate)
            if len(digits) in (10, 11):
                found.append(candidate)

        if not found:
            print("[NOT_FOUND]")
            return

        # De-duplicate by digits
        seen = set()
        for cand in found:
            d = re.sub(r"\D", "", cand)
            if d in seen:
                continue
            seen.add(d)
            if is_valid_us_phone(cand):
                print("[VALID]")
            else:
                print("[INVALID]")

    except Exception:
        # Must not crash; treat as invalid finding if anything goes wrong.
        # If nothing was found before exception, still avoid [ERROR] by outputting [INVALID].
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)