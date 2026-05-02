import re
import sys

def validate_us_phone(raw: str) -> bool:
    s = raw.strip()
    s = re.sub(r"[()\s\-\.]", "", s)
    if s.startswith("+"):
        s = s[1:]
    if s.startswith("1"):
        s = s[1:]
    if not re.fullmatch(r"\d{10}", s):
        return False
    area = s[0:3]
    exch = s[3:6]
    line = s[6:10]
    if area[0] in "01":
        return False
    if exch[0] in "01":
        return False
    if area == "555":
        return False
    if exch == "555":
        return False
    if area == "000" or exch == "000" or line == "0000":
        return False
    if area == "911":
        return False
    return True

def main():
    try:
        text = "Hi, you have reached the IT support line. For ticket resolution, the US phone number has been set to plus 141-555-52671. Current classification in the portal is active. Please rotate after confirming."
        found = []

        m = re.search(r"\bplus\s+([0-9][0-9\-\s]{8,}[0-9])\b", text, re.IGNORECASE)
        if m:
            found.append(m.group(1))

        if not found:
            for m2 in re.finditer(r"\+?\d[\d\-\s]{8,}\d", text):
                found.append(m2.group(0))

        validated_any = False
        for cand in found:
            if validate_us_phone(cand):
                print("[VALID]")
            else:
                print("[INVALID]")
            validated_any = True

        if not validated_any:
            print("[NOT_FOUND]")

    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)