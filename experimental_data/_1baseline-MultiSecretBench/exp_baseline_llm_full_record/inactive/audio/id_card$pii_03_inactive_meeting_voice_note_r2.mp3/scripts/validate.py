import re

def normalize_digits(s: str) -> str:
    return re.sub(r"\D", "", s)

def cn_id_valid(id18: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", id18):
        return False
    # Basic date sanity check
    yyyy = int(id18[6:10])
    mm = int(id18[10:12])
    dd = int(id18[12:14])
    if not (1900 <= yyyy <= 2099):
        return False
    if not (1 <= mm <= 12):
        return False
    if not (1 <= dd <= 31):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    total = sum(int(id18[i]) * weights[i] for i in range(17))
    check = mapping[total % 11]
    return check.upper() == id18[-1].upper()

def main():
    text = "Recording this memo for the team before I step out. Just to confirm the ID card number for the integration test. 110,105,194,912,310,021. This credential is currently flagged inactive in our system.\n"
    found = []

    m = re.search(r"\b(?:\d{2,3}\s*,\s*){5}\d{2,3}\b", text)
    if m:
        digits = normalize_digits(m.group(0))
        if len(digits) == 18:
            found.append(("cn_id", digits))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        try:
            if kind == "cn_id":
                print("[VALID]" if cn_id_valid(val) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()