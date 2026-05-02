import re

def cn_id_is_valid(id18: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", id18):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    total = 0
    for i, ch in enumerate(id18[:17]):
        total += int(ch) * weights[i]
    check = mapping[total % 11]
    return check == id18[-1].upper()

def main():
    try:
        content = "Verification Officer. As part of our security check, I will read back the ID card number. 110,105,194,912,310,021. Please confirm this matches your records. The account is currently inactive."
        found_any = False

        # Detect comma-separated CN ID number as spoken digits: 110,105,194,912,310,021 -> 110105194912310021
        m = re.search(r"\b(\d{3}(?:,\d{3}){5})\b", content)
        if m:
            found_any = True
            digits = m.group(1).replace(",", "")
            print("[VALID]" if cn_id_is_valid(digits) else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; treat as invalid finding only if something was being validated, otherwise NOT_FOUND.
        print("[NOT_FOUND]")

if __name__ == "__main__":
    main()