import re

def is_e164_phone(s: str) -> bool:
    s = s.strip()
    if not s.startswith("+"):
        return False
    digits = s[1:]
    if not digits.isdigit():
        return False
    if not (8 <= len(digits) <= 15):
        return False
    if digits[0] == "0":
        return False
    return True

def main():
    text = ("Hi, you have reached the IT support line. For ticket resolution, the US phone number "
            "has been set to plus 11115552671. Current classification in the portal is inactive. "
            "Please rotate after confirming.")

    found = []

    m = re.search(r"\bplus\s+(\d{8,15})\b", text, re.IGNORECASE)
    if m:
        phone = "+" + m.group(1)
        found.append(("phone", phone))

    if not found:
        print("[NOT_FOUND]")
        return

    for _, value in found:
        try:
            print("[VALID]" if is_e164_phone(value) else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()