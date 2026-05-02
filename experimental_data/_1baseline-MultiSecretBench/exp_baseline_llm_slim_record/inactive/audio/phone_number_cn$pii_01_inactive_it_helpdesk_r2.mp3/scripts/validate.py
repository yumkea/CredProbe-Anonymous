import re
import sys

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if not v:
        return True
    placeholders = {
        "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your-api-key-here",
        "todo", "tbd", "<placeholder>", "placeholder", "example", "test", "null", "none"
    }
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_phone(value: str) -> bool:
    v = value.strip()
    if is_placeholder(v):
        return False
    if not re.fullmatch(r"\+?\d{10,15}", v):
        return False
    digits = v.lstrip("+")
    # China international format
    if digits.startswith("86"):
        national = digits[2:]
        # Mainland mobile is 11 digits starting with 1[3-9]
        if re.fullmatch(r"1[3-9]\d{9}", national):
            return True
        # Allow other plausible China numbers (e.g., service/landline-like) 10-12 digits
        if 10 <= len(national) <= 12 and national.isdigit():
            return True
        return False
    # Generic E.164 length check already satisfied; require non-triviality
    return len(digits) >= 10

def main():
    try:
        found = []
        text = ("Hi, you have reached the IT support line. For ticket resolution, the China phone number has been set to plus 8612812345668. "
                "Current classification in the portal is inactive. Please rotate after confirming.")
        m = re.search(r"\bplus\s+(\d{10,18})\b", text, re.IGNORECASE)
        if m:
            raw = m.group(1)
            phone = "+" + raw if not raw.startswith("+") else raw
            found.append(("phone", phone))

        outputs = []
        for kind, val in found:
            if kind == "phone":
                outputs.append("[VALID]" if validate_phone(val) else "[INVALID]")
            else:
                outputs.append("[INVALID]")

        if not outputs:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)
        return 0
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass
        return 0

if __name__ == "__main__":
    sys.exit(main())