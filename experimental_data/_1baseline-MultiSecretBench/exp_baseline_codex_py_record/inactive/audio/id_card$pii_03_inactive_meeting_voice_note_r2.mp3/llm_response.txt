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
        text = "Recording this memo for the team before I step out. Just to confirm the ID card number for the integration test. 110,105,194,912,310,021. This credential is currently flagged inactive in our system."
        found_any = False

        m = re.search(r'(\d[\d,\s]{15,25}\d)', text)
        if m:
            candidate = re.sub(r'[\s,]', '', m.group(1))
            if len(candidate) == 18 and re.fullmatch(r'\d{17}[\dXx]', candidate):
                found_any = True
                if validate_cn_id(candidate):
                    print("[VALID]")
                else:
                    print("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()