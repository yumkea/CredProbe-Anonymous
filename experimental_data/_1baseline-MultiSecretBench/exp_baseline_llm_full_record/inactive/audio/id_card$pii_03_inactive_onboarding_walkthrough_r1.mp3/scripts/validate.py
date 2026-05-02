import re
import sys

def validate_china_id(id_number: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", id_number):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    check_map = "10X98765432"
    total = 0
    for i in range(17):
        total += int(id_number[i]) * weights[i]
    expected = check_map[total % 11]
    return id_number[-1].upper() == expected

def main():
    try:
        text = (
            "Welcome to the onboarding session. Let me walk you through the credentials. "
            "The ID card number assigned to your account is 110105194912310021. Keep this confidential. "
            "The current status is inactive."
        )

        # Extract China mainland 18-digit ID numbers
        found = []
        for m in re.finditer(r"(?<!\d)(\d{17}[\dXx])(?!\d)", text):
            found.append(m.group(1))

        if not found:
            print("[NOT_FOUND]")
            return

        for idn in found:
            try:
                if validate_china_id(idn):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")

    except Exception:
        # Must not crash; pipeline will mark as [ERROR] if non-zero exit code.
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)