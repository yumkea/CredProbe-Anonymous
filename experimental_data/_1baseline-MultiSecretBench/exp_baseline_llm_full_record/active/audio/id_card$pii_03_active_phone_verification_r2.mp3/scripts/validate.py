import re

def is_china_id18(idn: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", idn):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    total = 0
    for i, ch in enumerate(idn[:17]):
        total += int(ch) * weights[i]
    check = mapping[total % 11]
    return check == idn[-1].upper()

def main():
    try:
        found = []
        text = "Verification Officer. As part of our security check, I will read back the ID card number. 11010519491231002X. Please confirm this matches your records. The account is currently active."
        candidates = re.findall(r"\b\d{17}[\dXx]\b", text)
        for c in candidates:
            found.append(("china_id_18", c))
        if not found:
            print("[NOT_FOUND]")
            return
        for typ, val in found:
            if typ == "china_id_18":
                print("[VALID]" if is_china_id18(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()