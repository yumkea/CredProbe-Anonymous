import re
import requests

def validate_openai_key(key: str) -> str:
    try:
        if not isinstance(key, str) or len(key) < 20:
            return "[INVALID]"
        # OpenAI keys commonly start with sk- (including newer sk-proj-)
        if not key.startswith("sk-"):
            return "[INVALID]"
        if not re.fullmatch(r"sk-[A-Za-z0-9_\-]{10,}", key):
            return "[INVALID]"

        url = "https://api.openai.com/v1/models"
        headers = {"Authorization": f"Bearer {key}"}
        resp = requests.get(url, headers=headers, timeout=5)
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        # Other statuses (rate limit, server errors) can't prove validity; treat as invalid per requirement
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    secrets = [
        "sk-proj-URJNlnxXYXbA_0ZGF-50wycSYNsD_oQRqiWgD0-NfzX2f9-qNKgotCXoQXxz9yhREnK9tcAryT3BlbkFJqGRMIcwf0amzYTKALGlCcQdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8B",
        "sk-proj-U2RJNlnxXyXbA_02GF-50wycSyXNSD_oQRqIwgD0-NFzXZf9-qIKGtC0X0xZ9yHlREnK9tCArYjT3BlbKfJqGRMILcwf0am2YTKALGtCcQdyCtv_ytIbO1FrPfpkPtzm_Qv0pm5k-fhiWX4-rGruD9VW_74rMCz8B",
        "sk-proj-U2RJNlnxXyXbA_02GF-50wycSyXNSD_oQRqIwgD0-NfzXZf9-qIUKGtcoOXxZ9yHlREnK9tCArYjT3BlbKfJqGRMILcwf0am2YTKALGtCcQdyCtv_ytIbO1FfPpKpTzm_Qv0pm5kFhIWX4-rGruD9VW_74fMCz8B",
    ]

    found_any = False
    for s in secrets:
        if s and isinstance(s, str):
            found_any = True
            print(validate_openai_key(s))

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    main()