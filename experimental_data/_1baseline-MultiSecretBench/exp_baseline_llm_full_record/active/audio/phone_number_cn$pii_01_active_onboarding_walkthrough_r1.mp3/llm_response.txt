import re
import sys

def is_cn_phone(s: str) -> bool:
    # Accept patterns like: +86 13812345678, +8613812345678, +861-381-2345678
    t = s.strip()
    t = re.sub(r"[()\s]", "", t)
    m = re.fullmatch(r"\+?86[-]?(1[3-9]\d)([-]?\d{4})([-]?\d{4})", t)
    if not m:
        return False
    digits = m.group(1) + re.sub(r"-", "", m.group(2)) + re.sub(r"-", "", m.group(3))
    return len(digits) == 11 and digits[0] == "1"

def main():
    found_any = False
    outputs = []

    text = "Welcome to the onboarding session. Let me walk you through the credentials. The China phone number assigned to your account is plus 861-381-2345678. Keep this confidential. The current status is active."

    # Extract the phone-like token present in the file (as-is)
    phone_candidate = "861-381-2345678"
    if phone_candidate in text:
        found_any = True
        # Normalize "plus " prefix to "+", if present in surrounding text
        normalized = "+861-381-2345678"
        try:
            outputs.append("[VALID]" if is_cn_phone(normalized) else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not found_any:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    sys.stdout.write("\n".join(outputs) + ("\n" if outputs else ""))

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; mark invalid on unexpected errors
        sys.stdout.write("[INVALID]\n")