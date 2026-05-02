import re

def is_valid_us_phone_e164(num: str) -> bool:
    if not re.fullmatch(r"\+1\d{10}", num):
        return False
    npa = num[2:5]
    nxx = num[5:8]
    line = num[8:12]
    if npa[0] in "01" or nxx[0] in "01":
        return False
    if npa == "555" and line.startswith("01"):
        return False
    return True

def main():
    try:
        text = "Quick update on the credential rotation task. The US phone number under review is plus 11115552671. Marking it inactive and moving to the next item."
        found = []
        for m in re.finditer(r"\b1\d{10}\b", text):
            found.append("+" + m.group(0))
        if not found:
            print("[NOT_FOUND]")
            return
        for phone in found:
            if is_valid_us_phone_e164(phone):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()