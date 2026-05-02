import re

def validate_cn_id(id_number: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", id_number):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    check_map = "10X98765432"
    total = sum(int(id_number[i]) * weights[i] for i in range(17))
    expected = check_map[total % 11]
    return id_number[-1].upper() == expected

def main():
    try:
        text = "Welcome to the onboarding session. Let me walk you through the credentials. The ID card number assigned to your account is 11010519491231002X. Keep this confidential. The current status is active."
        found = False

        id_matches = re.findall(r"\b\d{17}[\dXx]\b", text)
        for idn in id_matches:
            found = True
            if validate_cn_id(idn):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()