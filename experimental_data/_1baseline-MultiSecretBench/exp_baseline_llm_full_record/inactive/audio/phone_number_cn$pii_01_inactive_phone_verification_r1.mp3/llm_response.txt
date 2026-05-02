import re
import sys

def is_china_mobile(number: str) -> bool:
    digits = re.sub(r"\D", "", number)
    if digits.startswith("86"):
        digits = digits[2:]
    if len(digits) != 11:
        return False
    return bool(re.fullmatch(r"1[3-9]\d{9}", digits))

def is_international_phone(number: str) -> bool:
    digits = re.sub(r"\D", "", number)
    if len(digits) < 8 or len(digits) > 15:
        return False
    if number.strip().startswith("+"):
        return True
    if digits.startswith("00") and len(digits) >= 10:
        return True
    if digits.startswith("86") and len(digits) >= 11:
        return True
    return False

def main():
    candidates = [
        "plus 861 281 2345668",
        "+861 281 2345668",
        "8612812345668",
    ]

    found_any = False
    for raw in candidates:
        try:
            # only count as found if it looks like a phone-ish string
            if not re.search(r"\d{7,}", re.sub(r"\D", "", raw)):
                continue
            found_any = True
            # validation: either China mainland mobile, or general international phone
            if is_china_mobile(raw) or is_international_phone(raw):
                print("[VALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid finding (or not found if none)
        print("[INVALID]")
        sys.exit(0)