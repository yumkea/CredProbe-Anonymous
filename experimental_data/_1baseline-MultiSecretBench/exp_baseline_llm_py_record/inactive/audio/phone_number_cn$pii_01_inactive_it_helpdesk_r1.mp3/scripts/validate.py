import re
import sys

def is_cn_mobile(number: str) -> bool:
    s = re.sub(r"[^\d]", "", number)
    if s.startswith("86") and len(s) == 13:
        s = s[2:]
    return bool(re.fullmatch(r"1[3-9]\d{9}", s))

def is_international_e164ish(number: str) -> bool:
    s = number.strip()
    if s.startswith("+"):
        s2 = re.sub(r"[^\d]", "", s[1:])
        return 8 <= len(s2) <= 15
    return False

def main():
    try:
        text = "IT Help Desk. This is Alex. I am reading back the China phone number from the ticketing system. Plus 86, 128-12345668. Status is currently showing as inactive. Let me know if this needs to be updated.\n"
        candidates = set()

        for m in re.finditer(r"\+\s*86[\s,\-]*(\d[\d\-\s]{7,20}\d)", text):
            candidates.add("+86 " + m.group(1).strip())

        for m in re.finditer(r"\b86[\s,\-]+(\d[\d\-\s]{7,20}\d)\b", text):
            candidates.add("+86 " + m.group(1).strip())

        printed = 0
        for c in sorted(candidates):
            if is_cn_mobile(c) or is_international_e164ish(c):
                print("[VALID]")
            else:
                print("[INVALID]")
            printed += 1

        if printed == 0:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)