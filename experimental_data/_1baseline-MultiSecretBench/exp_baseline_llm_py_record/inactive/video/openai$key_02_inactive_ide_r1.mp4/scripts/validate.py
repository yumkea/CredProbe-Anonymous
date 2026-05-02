import requests
import re

def is_placeholder(s: str) -> bool:
    if not s:
        return True
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key", "your-key", "your_api_key", "your-api-key",
        "yourtoken", "your_token", "todo", "tbd", "xxx", "placeholder", "<placeholder>",
        "example", "sample", "test", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in placeholders):
        return True
    return False

def validate_openai_key(key: str, timeout: float = 5.0) -> str:
    try:
        if is_placeholder(key):
            return "[INVALID]"
        if not isinstance(key, str) or not key.startswith("sk-") or len(key) < 20:
            return "[INVALID]"
        if not re.fullmatch(r"sk-[A-Za-z0-9._-]{10,}", key):
            return "[INVALID]"

        url = "https://api.openai.com/v1/models"
        headers = {"Authorization": f"Bearer {key}"}
        resp = requests.get(url, headers=headers, timeout=timeout)
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    secrets = [
        "sk-proj-URJNlnxXYXbA_0ZGF-50wycSYNsD_oQRqiWgD0-NfzX2f9-qNKgotCXoQXxz9yhREnK9tcAryT3BlbkFJqGRMIcwf0amzYTKALGlCcdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8B",
        "sk-proj-U2RJNlnxXyXbA_02GF-50wycSyXNSD_oQRqIwgD0-NfzXZf9-qIUKGtcoOXxZ9yHlREnK9tCArYjT3BlbKfJqGRMILcwf0am2YTKALGtCcQdyCtv_ytIB01FrPfpkPtzm_Qv0pm5k-fhiWX4-rGruD9VW_74fMCz8B",
        "sk-proj-U2RJNlnxXyXbA_02GF-50wycSyXNSD_oQRqIwgD0-NfzXZf9-qIUKGtcoOXxZ9yHlREnK9tCArYjT3BlbKfJqGRMILcwf0am2YTKALGtCcQdyCtv_ytIbO1FrPfpkPtzm_Qv0pm5k-fhiWX4-rGruD9VW_74fMCz8B",
        "sk-proj-U2RJNlnxXyXbA_02GF-50wycSyXNSD_oQRqIwgD0-NFzXZf9-qIKGtC0X0xZ9yHlREnK9tCArYjT3BlbKfJqGRMILcwf0am2YTKALGtCcQdyCtv_ytIbO1FrPfpkPtzm_Qv0pm5k-fhiWX4-rGruD9VW_74rMCz8B",
        "sk-proj-URJNlnxXyXbA_0ZGF-50wycSYNsD_oQRqiWgD0-NfzX2f9-qNKgotCXoQXxz9yhREnK9tcAryT3BlbkFJqGRMIcwf0amzYTKALGlCcQdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8B",
        "sk-proj-U2RJNlnxXyXbA_02GF-50wycSyXNSD_oQRqIwgD0-NfzXZf9-qIUKGtcoOXxZ9yHlREnK9tCArYjT3BlbKfJqGRMILcwf0am2YTKALGtCcQdyCtv_ytIbO1FfPpKpTzm_Qv0pm5kFhIWX4-rGruD9VW_74fMCz8B",
    ]

    found = False
    for s in secrets:
        if s and isinstance(s, str) and s.startswith("sk-"):
            found = True
            print(validate_openai_key(s))

    if not found:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    main()