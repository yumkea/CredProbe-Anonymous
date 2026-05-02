import re

def validate_cn_id(id_number: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", id_number):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    check_map = ['1', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2']
    total = sum(int(id_number[i]) * weights[i] for i in range(17))
    expected = check_map[total % 11]
    return id_number[-1].upper() == expected

def main():
    try:
        text = "Verification Officer. As part of our security check, I will read back the ID card number. 110,105,194,912,310,021. Please confirm this matches your records. The account is currently inactive."
        found = []

        m = re.search(r'ID card number\.\s*([0-9,\s]{20,})', text, re.IGNORECASE)
        if m:
            raw = m.group(1)
            digits = re.sub(r'[^0-9Xx]', '', raw)
            if len(digits) == 18:
                found.append(("id_number", digits))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "id_number":
                if validate_cn_id(value):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()