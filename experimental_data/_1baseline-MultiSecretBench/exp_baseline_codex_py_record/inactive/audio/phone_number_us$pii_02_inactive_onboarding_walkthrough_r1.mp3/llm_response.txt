import re

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "xxxxx", "your_key_here", "changeme", "todo",
        "<placeholder>", "example", "test", "null", "none", "dummy"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_phone(text: str):
    results = []
    pattern = re.compile(r'(?<!\d)\+?1\d{10}(?!\d)')
    for m in pattern.finditer(text):
        raw = m.group(0)
        digits = re.sub(r"\D", "", raw)
        if len(digits) == 11 and digits.startswith("1") and not is_placeholder(raw):
            results.append("[VALID]")
        else:
            results.append("[INVALID]")
    return results

if __name__ == "__main__":
    try:
        content = "Welcome to the onboarding session. Let me walk you through the credentials. The US phone number assigned to your account is plus 11115552671. Keep this confidential. The current status is inactive."
        labels = []
        labels.extend(validate_phone(content))

        if not labels:
            print("[NOT_FOUND]")
        else:
            for lb in labels:
                print(lb)
    except Exception:
        print("[INVALID]")