import re

def is_valid_ssn(s: str) -> bool:
    if not re.fullmatch(r"\d{3}-\d{2}-\d{4}", s):
        return False
    area = int(s[:3])
    group = int(s[4:6])
    serial = int(s[7:])
    if area == 0 or area == 666 or area >= 900:
        return False
    if group == 0 or serial == 0:
        return False
    return True

def main():
    found = []
    text = "Recording this memo for the team before I step out. Just to confirm the social security number for the integration test. 123456. This credential is currently flagged inactive in our system."
    m = re.search(r"\bsocial security number\b.*?(\d{3}-\d{2}-\d{4}|\d{9}|\d{6})", text, flags=re.IGNORECASE | re.DOTALL)
    if m:
        found.append(("ssn_candidate", m.group(1)))

    if not found:
        print("[NOT_FOUND]")
        return

    for _, val in found:
        try:
            print("[VALID]" if is_valid_ssn(val) else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()