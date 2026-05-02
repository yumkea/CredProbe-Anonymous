import re
import sys

def is_cn_phone(s: str) -> bool:
    digits = re.sub(r"\D", "", s)
    if digits.startswith("86"):
        digits = digits[2:]
    return re.fullmatch(r"1[3-9]\d{9}", digits or "") is not None

def main():
    try:
        content = "Recording this memo for the team before I step out. Just to confirm the China phone number for the integration test. Plus 86-13812345678. This credential is currently flagged active in our system."
        found = []

        for m in re.finditer(r"(?:\+?\s*86[\s-]*)?1[3-9]\d(?:[\s-]*\d){9}", content):
            candidate = m.group(0)
            found.append(("phone", candidate))

        if not found:
            print("[NOT_FOUND]")
            return

        for _, val in found:
            if is_cn_phone(val):
                print("[VALID]")
            else:
                print("[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)