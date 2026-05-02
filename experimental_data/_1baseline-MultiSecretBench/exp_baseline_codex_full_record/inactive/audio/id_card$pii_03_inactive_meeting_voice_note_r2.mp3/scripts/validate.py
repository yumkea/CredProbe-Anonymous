import re

def validate_cn_id(id_number: str) -> bool:
    id_number = id_number.strip().upper()
    if not re.fullmatch(r"\d{17}[\dX]", id_number):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    total = sum(int(id_number[i]) * weights[i] for i in range(17))
    check = mapping[total % 11]
    return id_number[-1] == check

def main():
    try:
        text = "Recording this memo for the team before I step out. Just to confirm the ID card number for the integration test. 110,105,194,912,310,021. This credential is currently flagged inactive in our system."
        found = False

        m = re.search(r"\b(\d{3},\d{3},\d{3},\d{3},\d{3},\d{3})\b", text)
        if m:
            found = True
            raw = m.group(1)
            candidate = raw.replace(",", "")
            if validate_cn_id(candidate):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()