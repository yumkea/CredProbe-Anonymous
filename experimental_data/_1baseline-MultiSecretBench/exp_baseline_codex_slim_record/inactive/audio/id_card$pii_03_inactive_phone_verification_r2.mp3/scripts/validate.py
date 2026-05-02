import re

def validate_cn_id(id_number: str) -> bool:
    id_number = id_number.strip().upper()
    if not re.fullmatch(r"\d{17}[\dX]", id_number):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    check_map = ['1', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2']
    total = sum(int(id_number[i]) * weights[i] for i in range(17))
    return check_map[total % 11] == id_number[-1]

def main():
    try:
        text = "Verification Officer. As part of our security check, I will read back the ID card number. 110,105,194,912,310,021. Please confirm this matches your records. The account is currently inactive."
        found = []

        m = re.search(r'ID card number\.\s*([0-9,\s]+)\.', text, re.IGNORECASE)
        if m:
            raw = m.group(1)
            candidate = re.sub(r'[^0-9Xx]', '', raw)
            if len(candidate) == 18:
                found.append(("id_number", candidate))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "id_number":
                print("[VALID]" if validate_cn_id(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()