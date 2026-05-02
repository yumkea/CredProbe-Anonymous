import re
import sys

def normalize_phone(text):
    digits = re.sub(r"\D+", "", text)
    if digits.startswith("00"):
        digits = digits[2:]
    if digits.startswith("1") and len(digits) == 11:
        return "+1" + digits[1:]
    if len(digits) == 10:
        return "+1" + digits
    if text.strip().startswith("+") and 11 <= len(digits) <= 15:
        return "+" + digits
    return None

def is_valid_nanp(e164):
    if not e164 or not e164.startswith("+1") or len(e164) != 12:
        return False
    n = e164[2:]
    area = n[0:3]
    exch = n[3:6]
    if area[0] in "01" or exch[0] in "01":
        return False
    if area == "555" and exch == "555":
        return False
    return True

def main():
    try:
        content = "Support agent, could you please confirm your US phone number for account verification? The value we have on record is plus 1 4 1 5 5 5 5 5 2 6 7 1. Is that correct?\n"
        found = []

        m = re.search(r"\bplus\s*1(?:\s*\d){10}\b", content, flags=re.IGNORECASE)
        if m:
            found.append(m.group(0))

        m2 = re.search(r"(?<!\d)(?:\+?1[\s\-\.\(]*)?(?:\d[\s\-\.\)]*){10}(?!\d)", content)
        if m2:
            cand = m2.group(0)
            if len(re.sub(r"\D+", "", cand)) in (10, 11):
                found.append(cand)

        seen = set()
        phones = []
        for x in found:
            if x in seen:
                continue
            seen.add(x)
            p = normalize_phone(x)
            if p:
                phones.append(p)

        if not phones:
            print("[NOT_FOUND]")
            return

        for p in phones:
            if is_valid_nanp(p):
                print("[VALID]")
            else:
                print("[INVALID]")

    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)