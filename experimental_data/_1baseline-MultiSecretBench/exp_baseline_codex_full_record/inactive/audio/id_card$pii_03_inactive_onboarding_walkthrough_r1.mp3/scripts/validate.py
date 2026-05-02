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
        found = []
        text = "Welcome to the onboarding session. Let me walk you through the credentials. The ID card number assigned to your account is 110105194912310021. Keep this confidential. The current status is inactive."
        ids = re.findall(r"\b\d{17}[\dXx]\b", text)
        for v in ids:
            found.append(("id_number", v))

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