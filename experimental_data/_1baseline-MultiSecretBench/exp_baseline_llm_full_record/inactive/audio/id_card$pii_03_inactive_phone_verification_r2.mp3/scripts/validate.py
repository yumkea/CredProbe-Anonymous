import re

def validate_china_id18(id18: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", id18):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    s = 0
    for i in range(17):
        s += int(id18[i]) * weights[i]
    check = mapping[s % 11]
    return id18[-1].upper() == check

def main():
    try:
        text = ("Verification Officer. As part of our security check, I will read back the ID card number. "
                "110,105,194,912,310,021. Please confirm this matches your records. The account is currently inactive.")
        detected = []

        # Detect China 18-digit ID number spoken with commas (6 groups of 3 digits)
        m = re.search(r"\b(\d{3}),(\d{3}),(\d{3}),(\d{3}),(\d{3}),(\d{3})\b", text)
        if m:
            id18 = "".join(m.groups())
            detected.append(("cn_id18", id18))

        if not detected:
            print("[NOT_FOUND]")
            return

        for kind, value in detected:
            if kind == "cn_id18":
                print("[VALID]" if validate_china_id18(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; treat as invalid detection/validation result.
        print("[INVALID]")

if __name__ == "__main__":
    main()