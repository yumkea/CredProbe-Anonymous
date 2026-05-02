import re

def is_valid_us_ssn(ssn: str) -> bool:
    if not re.fullmatch(r"\d{3}-\d{2}-\d{4}", ssn):
        return False
    area, group, serial = ssn.split("-")
    if area == "000" or area == "666" or 900 <= int(area) <= 999:
        return False
    if group == "00" or serial == "0000":
        return False
    return True

def main():
    text = "Verification Officer. As part of our security check, I will read back the social security number. 123456. Please confirm this matches your records. The account is currently inactive."
    outputs = []

    # Detect potential SSN-like references and nearby numeric candidate
    if re.search(r"social security number", text, re.IGNORECASE):
        m = re.search(r"\b(\d{3}-\d{2}-\d{4})\b", text)
        if m:
            outputs.append("[VALID]" if is_valid_us_ssn(m.group(1)) else "[INVALID]")
        else:
            # Mentioned SSN but provided value is not in valid SSN format
            m2 = re.search(r"\b(\d{6,9})\b", text)
            if m2:
                outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for o in outputs:
            print(o)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")