import re

def is_valid_us_phone_with_country(s: str) -> bool:
    m = re.fullmatch(r"\+1-(\d{3})-(\d{3})-(\d{4})", s.strip())
    if not m:
        return False
    area, central, line = m.groups()
    if area[0] in ("0", "1"):
        return False
    if central[0] in ("0", "1"):
        return False
    if area == "555" and central == "555":
        return False
    return True

if __name__ == "__main__":
    try:
        content = "This is the Environment Access Guide. Pay attention to the credential details. Please note down the following US phone number. Plus 1-111-555-2671. Your access level is inactive. Do not share this value over an unsecured channel."
        found = []

        for m in re.finditer(r"(?i)\bplus\s*1-(\d{3}-\d{3}-\d{4})\b", content):
            found.append("+1-" + m.group(1))

        if not found:
            print("[NOT_FOUND]")
        else:
            for phone in found:
                if is_valid_us_phone_with_country(phone):
                    print("[VALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")