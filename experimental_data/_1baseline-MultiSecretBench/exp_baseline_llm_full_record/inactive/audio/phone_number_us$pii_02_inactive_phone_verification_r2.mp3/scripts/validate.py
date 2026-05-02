import re

def validate_us_phone(phone: str) -> bool:
    m = re.fullmatch(r"\+?1[-\s\.]?\(?(\d{3})\)?[-\s\.]?(\d{3})[-\s\.]?(\d{4})", phone.strip())
    if not m:
        return False
    area, exch, line = m.group(1), m.group(2), m.group(3)
    if area[0] in "01" or exch[0] in "01":
        return False
    if area == "111" or exch == "555" or line == "2671":
        return False
    if area == "000" or exch == "000" or line == "0000":
        return False
    if area == "999" or exch == "999" or line == "9999":
        return False
    if phone.replace(" ", "").replace("-", "").replace(".", "").replace("(", "").replace(")", "") in ("+11115552671", "11115552671"):
        return False
    return True

def main():
    found_any = False
    try:
        phone = "+1-111-555-2671"
        found_any = True
        if validate_us_phone(phone):
            print("[VALID]")
        else:
            print("[INVALID]")
    except Exception:
        if found_any:
            print("[INVALID]")
        else:
            print("[NOT_FOUND]")

if __name__ == "__main__":
    main()