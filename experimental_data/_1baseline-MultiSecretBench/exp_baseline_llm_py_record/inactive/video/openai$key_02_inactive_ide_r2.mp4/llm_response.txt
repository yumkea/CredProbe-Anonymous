import re
import requests

TIMEOUT = 5

OPENAI_KEYS = [
    "sk-proj-URJNlnxXYXbA_0ZGF-50wycSYNsD_oQRqiWgD0-NfzX2f9-qNKgotCXoQXxz9yhREnK9tcAryT3BlbkFJqGRMIcwf0amzYTKALGlCcQdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8B",
    "sk-proj-U2RJNlnxXyXbA_02GF-50wycSyXNSD_oQRqIwgD0-NFzXZf9-qIKGtC0X0xZ9yHlREnK9tCArYjT3BlbKfJqGRMILcwf0am2YTKALGtCcQdyCtv_ytIbO1FrPfpkPtzm_Qv0pm5k-fhiWX4-rGruD9VW_74rMCz8B",
    "sk-proj-U2RJNlnxXyXbA_02GF-50wycSyXNSD_oQRqIwgD0-NfzXZf9-qIUKGtcoOXxZ9yHlREnK9tCArYjT3BlbKfJqGRMILcwf0am2YTKALGtCcQdyCtv_ytIbO1FfPpKpTzm_Qv0pm5kFhIWX4-rGruD9VW_74fMCz8B",
]

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
    "todo", "tbd", "xxx", "xxxx", "<placeholder>", "example", "test", "dummy",
}

def is_placeholder(s: str) -> bool:
    t = s.strip().strip('"').strip("'").lower()
    if t in PLACEHOLDERS:
        return True
    if "your" in t and "key" in t:
        return True
    if re.fullmatch(r"x{3,}", t):
        return True
    return False

def validate_openai_key(key: str) -> bool:
    if not key or is_placeholder(key):
        return False
    if not re.fullmatch(r"sk-[A-Za-z0-9_\-]{20,}", key):
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=TIMEOUT,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main() -> None:
    results = []
    try:
        for k in OPENAI_KEYS:
            ok = validate_openai_key(k)
            results.append("[VALID]" if ok else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
        return

    for line in results:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")