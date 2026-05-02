import re

def is_valid_us_e164_phone(text):
    t = text.strip().replace(" ", "")
    if t.startswith("plus"):
        t = "+" + t[4:]
    if re.fullmatch(r"\+1[2-9]\d{9}", t):
        return True
    return False

if __name__ == "__main__":
    try:
        findings = ["plus 14155552671"]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for v in findings:
                print("[VALID]" if is_valid_us_e164_phone(v) else "[INVALID]")
    except Exception:
        print("[INVALID]")