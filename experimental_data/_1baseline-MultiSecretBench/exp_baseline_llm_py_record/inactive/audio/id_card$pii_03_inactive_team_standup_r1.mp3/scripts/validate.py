import re
import sys

def is_cn_id18(idn: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", idn or ""):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    check_map = "10X98765432"
    total = sum(int(idn[i]) * weights[i] for i in range(17))
    check = check_map[total % 11]
    return idn[-1].upper() == check

def main():
    try:
        text = ("Quick update on the credential rotation task. The ID card number under review is "
                "110105194912310021. Marking it inactive and moving to the next item.")
        findings = []

        # CN 18-digit ID number detection (strict)
        for m in re.finditer(r"(?<!\d)(\d{17}[\dXx])(?!\d)", text):
            findings.append(("cn_id18", m.group(1)))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in findings:
            if kind == "cn_id18":
                sys.stdout.write("[VALID]\n" if is_cn_id18(value) else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()