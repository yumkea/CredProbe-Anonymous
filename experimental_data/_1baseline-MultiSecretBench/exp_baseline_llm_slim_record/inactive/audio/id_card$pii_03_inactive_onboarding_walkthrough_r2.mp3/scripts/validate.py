import re

def normalize_digits(s: str) -> str:
    return re.sub(r"\D", "", s)

def validate_cn_id18(idnum: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", idnum):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    total = 0
    for i in range(17):
        total += int(idnum[i]) * weights[i]
    check = mapping[total % 11]
    return check == idnum[-1].upper()

def main():
    labels = []
    try:
        raw = "110,105,194,912,310,021"
        digits = normalize_digits(raw)
        if digits:
            if validate_cn_id18(digits):
                labels.append("[VALID]")
            else:
                labels.append("[INVALID]")
        if not labels:
            print("[NOT_FOUND]")
        else:
            for lab in labels:
                print(lab)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()