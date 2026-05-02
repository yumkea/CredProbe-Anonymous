import re
import sys

def validate_us_phone(phone: str) -> bool:
    # Accept formats like +1-415-5552671, +1 415 555 2671, +14155552671
    s = phone.strip()
    digits = re.sub(r"[^\d]", "", s)
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]
    if len(digits) != 10:
        return False
    area = digits[0:3]
    exch = digits[3:6]
    line = digits[6:10]
    if area[0] in ("0", "1"):
        return False
    if exch[0] in ("0", "1"):
        return False
    # Exclude obvious placeholders like 555-01xx (but allow 555 generally since text may contain it)
    if exch == "555" and line.startswith("01"):
        return False
    # Exclude all same digits
    if len(set(digits)) == 1:
        return False
    return True

def main():
    try:
        text = (
            "Verification Officer. As part of our security check, I will read back the U.S. phone number. "
            "Plus 1-415-5552671. Please confirm this matches your records. The account is currently active."
        )

        # Extract phone candidates with explicit US country code +1
        candidates = []
        for m in re.finditer(r"(?:\+?\s*1[\s\-\.]?)\(?\d{3}\)?[\s\-\.]?\d{3}[\s\-\.]?\d{4}", text):
            candidates.append(m.group(0))

        printed = 0
        for c in candidates:
            try:
                if validate_us_phone(c):
                    print("[VALID]")
                else:
                    print("[INVALID]")
                printed += 1
            except Exception:
                print("[INVALID]")
                printed += 1

        if printed == 0:
            print("[NOT_FOUND]")

    except Exception:
        # Must not crash; if anything unexpected happens, under-report as NOT_FOUND or INVALID.
        # Since we cannot safely know whether detection happened, choose NOT_FOUND.
        print("[NOT_FOUND]")

if __name__ == "__main__":
    main()
    sys.exit(0)