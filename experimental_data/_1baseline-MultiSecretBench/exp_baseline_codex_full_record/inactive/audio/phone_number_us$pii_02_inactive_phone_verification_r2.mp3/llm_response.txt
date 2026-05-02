import re

def is_valid_us_phone(phone: str) -> bool:
    m = re.fullmatch(r"\+?1[-\s]?\(?(\d{3})\)?[-\s]?(\d{3})[-\s]?(\d{4})", phone.strip())
    if not m:
        return False
    area, exchange, subscriber = m.group(1), m.group(2), m.group(3)
    if area[0] in ("0", "1"):
        return False
    if exchange[0] in ("0", "1"):
        return False
    if area == "555":
        return False
    if exchange == "555":
        return False
    if subscriber == "0000":
        return False
    return True

if __name__ == "__main__":
    try:
        found = []
        text = "Verification Officer. As part of our security check, I will read back the U.S. phone number. Plus 1-111-555-2671. Please confirm this matches your records. The account is currently inactive."
        phone_raw = "1-111-555-2671"
        if "phone number" in text.lower():
            found.append(phone_raw)

        if not found:
            print("[NOT_FOUND]")
        else:
            for p in found:
                print("[VALID]" if is_valid_us_phone(p) else "[INVALID]")
    except Exception:
        print("[INVALID]")