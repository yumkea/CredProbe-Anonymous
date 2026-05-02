import re
import sys

def is_valid_us_phone(text: str) -> bool:
    digits = re.sub(r"\D", "", text)
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]
    if len(digits) != 10:
        return False
    npa = digits[0:3]
    nxx = digits[3:6]
    line = digits[6:10]
    if npa[0] in "01" or nxx[0] in "01":
        return False
    # Basic sanity rules; allow common test-like numbers but still structurally valid.
    if line == "0000":
        return False
    return True

def extract_phones(content: str):
    # Prefer explicit +<country>-<area>-<local> patterns; avoid generic digit runs.
    pattern = re.compile(r"\+\s*1[-\s.]?\(?\d{3}\)?[-\s.]?\d{3}[-\s.]?\d{4}\b")
    return pattern.findall(content)

def main():
    content = (
        "Verification Officer. As part of our security check, I will read back the U.S. phone number. "
        "Plus 1-415-5552671. Please confirm this matches your records. The account is currently active."
    )

    found = []

    # Detect phone number
    phones = extract_phones(content)
    for ph in phones:
        found.append(("phone", ph))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "phone":
                print("[VALID]" if is_valid_us_phone(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; mark as invalid for a single detected item, otherwise not found.
        print("[INVALID]")
        sys.exit(0)