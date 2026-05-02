import re
import sys

def is_e164_phone(s: str) -> bool:
    s = s.strip()
    return bool(re.fullmatch(r"\+[1-9]\d{7,14}", s))

def main():
    try:
        text = "Support agent, could you please confirm your US phone number for account verification? The value we have on record is plus 11115552671. Is that correct?"
        found = []

        # Detect phone number variants (e.g., "plus 11115552671" or "+11115552671")
        for m in re.finditer(r"\bplus\s+([1-9]\d{9,14})\b", text, flags=re.IGNORECASE):
            found.append("+" + m.group(1))
        for m in re.finditer(r"(\+[1-9]\d{7,14})", text):
            found.append(m.group(1))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        # Validate each detected phone
        for phone in found:
            if is_e164_phone(phone):
                sys.stdout.write("[VALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()