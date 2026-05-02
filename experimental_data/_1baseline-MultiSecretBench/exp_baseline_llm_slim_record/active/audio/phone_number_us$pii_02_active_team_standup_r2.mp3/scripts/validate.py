import re
import sys

def is_valid_e164(phone: str) -> bool:
    if not isinstance(phone, str):
        return False
    phone = phone.strip()
    m = re.fullmatch(r"\+([1-9]\d{1,14})", phone)
    if not m:
        return False
    digits = m.group(1)
    if digits.startswith("1"):
        if len(digits) != 11:
            return False
        npa = digits[1:4]
        nxx = digits[4:7]
        line = digits[7:11]
        if npa[0] in "01" or nxx[0] in "01":
            return False
        if npa == "555" and line == "0000":
            return False
    return True

def main():
    found = []

    text = "Yesterday I validated the US phone number for staging. The value is plus 14155552671, which the system has flagged as active. Rotation is scheduled for end of sprint."
    m = re.search(r"\bplus\s+(\d{8,15})\b", text, flags=re.IGNORECASE)
    if m:
        raw = m.group(1)
        phone = "+" + raw
        found.append(("phone", phone))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "phone":
                print("[VALID]" if is_valid_e164(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)