import re
import sys

def is_us_e164_or_intl(phone: str) -> bool:
    s = phone.strip()
    s = re.sub(r"[()\s]", "", s)
    s = s.replace("plus", "+")
    s = re.sub(r"(?i)^plus", "+", s)
    s = re.sub(r"[^\d+]", "", s)
    if not s.startswith("+"):
        return False
    digits = s[1:]
    if not digits.isdigit():
        return False
    if len(digits) < 8 or len(digits) > 15:
        return False
    return True

def main():
    try:
        content = "Hi, you have reached the IT support line. For ticket resolution, the US phone number has been set to plus 141-555-52671. Current classification in the portal is active. Please rotate after confirming.\n"
        found = []

        # Phone detection (lenient): "plus ..." or +... patterns
        phone_candidates = set()

        # capture phrase "plus 141-555-52671"
        for m in re.finditer(r"(?i)\bplus\s*[\d][\d\-\s()]{6,}\d\b", content):
            phone_candidates.add(m.group(0))

        # capture explicit + phones if present
        for m in re.finditer(r"\+\d[\d\-\s()]{6,}\d", content):
            phone_candidates.add(m.group(0))

        for cand in phone_candidates:
            found.append(("phone", cand))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "phone":
                if is_us_e164_or_intl(val):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            else:
                print("[INVALID]")

    except Exception:
        # Must not crash; treat as invalid result if something went wrong
        print("[INVALID]")

if __name__ == "__main__":
    main()