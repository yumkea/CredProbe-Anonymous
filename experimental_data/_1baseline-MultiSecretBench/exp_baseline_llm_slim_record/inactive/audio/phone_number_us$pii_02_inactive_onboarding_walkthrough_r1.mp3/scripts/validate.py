import re
import sys

def is_valid_us_e164_phone(s: str) -> bool:
    s = s.strip()
    if not re.fullmatch(r"\+1\d{10}", s):
        return False
    n = s[2:]
    area = n[:3]
    exchange = n[3:6]
    if area[0] in "01":
        return False
    if exchange[0] in "01":
        return False
    if area == "555":
        return False
    return True

def main():
    items = []
    text = "Welcome to the onboarding session. Let me walk you through the credentials. The US phone number assigned to your account is plus 11115552671. Keep this confidential. The current status is inactive."
    m = re.search(r"\bplus\s+(\d{11})\b", text, flags=re.IGNORECASE)
    if m:
        digits = m.group(1)
        items.append(("+1" + digits, "phone"))

    if not items:
        print("[NOT_FOUND]")
        return

    for val, typ in items:
        try:
            if typ == "phone":
                if is_valid_us_e164_phone(val):
                    print("[VALID]")
                else:
                    print("[INVALID]")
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
    sys.exit(0)