import re

def is_valid_us_phone_e164(val: str) -> bool:
    s = val.strip().replace(" ", "")
    if s.startswith("plus"):
        s = "+" + s[4:]
    if not re.fullmatch(r"\+1\d{10}", s):
        return False
    npa = s[2:5]
    nxx = s[5:8]
    if npa[0] in ("0", "1"):
        return False
    if nxx[0] in ("0", "1"):
        return False
    return True

def main():
    try:
        text = "Quick update on the credential rotation task. The US phone number under review is plus 11115552671. Marking it inactive and moving to the next item."
        found = []

        for m in re.finditer(r"plus\s*1\d{10}|\+1\d{10}", text, flags=re.IGNORECASE):
            found.append(m.group(0))

        if not found:
            print("[NOT_FOUND]")
            return

        for item in found:
            if is_valid_us_phone_e164(item):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()