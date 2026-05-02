import re

def is_valid_ssn(value: str) -> bool:
    if not re.fullmatch(r"\d{3}-\d{2}-\d{4}", value):
        return False
    area = int(value[:3])
    group = int(value[4:6])
    serial = int(value[7:11])
    if area == 0 or area == 666 or area >= 900:
        return False
    if group == 0 or serial == 0:
        return False
    return True

def main():
    try:
        text = "IT Help Desk. This is Alex. I am reading back the social security number from the ticketing system. 123456. Status is currently showing as inactive. Let me know if this needs to be updated."
        found = []

        ssn_pattern = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
        for m in ssn_pattern.findall(text):
            found.append(("ssn", m))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "ssn":
                print("[VALID]" if is_valid_ssn(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()