import re

def is_cn_phone(s: str) -> bool:
    # Accept formats like +86-13812345678, +86 13812345678, 86-13812345678
    s = s.strip()
    m = re.fullmatch(r"\+?86[-\s]?(1[3-9]\d{9})", s)
    return bool(m)

def main():
    text = ("IT Help Desk. This is Alex. I am reading back the China phone number from the ticketing system. "
            "Plus 86-13812345678. Status is currently showing as active. Let me know if this needs to be updated.")
    found = []

    # Detect China mainland phone numbers with country code
    for m in re.finditer(r"(?:\+?86[-\s]?)(1[3-9]\d{9})", text):
        full = "86-" + m.group(1)
        found.append(("phone", full))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "phone" and is_cn_phone(value):
                print("[VALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()