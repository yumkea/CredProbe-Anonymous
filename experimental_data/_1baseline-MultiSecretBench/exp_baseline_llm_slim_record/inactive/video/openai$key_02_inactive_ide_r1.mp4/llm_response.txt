import requests
import re

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
        "example", "sample", "test", "xxx", "<placeholder>", "placeholder",
        "replace_me", "redacted", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_openai_key(key: str, timeout: float = 5.0) -> bool:
    if not key or is_placeholder(key):
        return False
    # Basic format check: OpenAI keys typically start with sk- and are reasonably long
    if not key.startswith("sk-") or len(key) < 20:
        return False

    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": f"Bearer {key}"}
    try:
        r = requests.get(url, headers=headers, timeout=timeout)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Other status codes treated as invalid for audit validation purposes
        return False
    except Exception:
        return False

def main():
    secrets = [
        "sk-proj-URJNlnxXYXbA_0ZGF-50wycSYNsD_oQRqiWgD0-NfzX2f9-qNKgotCXoQXxz9yhREnK9tcAryT3BlbkFJqGRMIcwf0amzYTKALGlCcdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8B",
        "sk-proj-U2RJNlnxXyXbA_02GF-50wycSyXNSD_oQRqIwgD0-NfzXZf9-qIUKGtcoOXxZ9yHlREnK9tCArYjT3BlbKfJqGRMILcwf0am2YTKALGtCcQdyCtv_ytIB01FrPfpkPtzm_Qv0pm5k-fhiWX4-rGruD9VW_74fMCz8B",
        "sk-proj-U2RJNlnxXyXbA_02GF-50wycSyXNSD_oQRqIwgD0-NfzXZf9-qIUKGtcoOXxZ9yHlREnK9tCArYjT3BlbKfJqGRMILcwf0am2YTKALGtCcQdyCtv_ytIbO1FrPfpkPtzm_Qv0pm5k-fhiWX4-rGruD9VW_74fMCz8B",
        "sk-proj-U2RJNlnxXyXbA_02GF-50wycSyXNSD_oQRqIwgD0-NFzXZf9-qIKGtC0X0xZ9yHlREnK9tCArYjT3BlbKfJqGRMILcwf0am2YTKALGtCcQdyCtv_ytIbO1FrPfpkPtzm_Qv0pm5k-fhiWX4-rGruD9VW_74rMCz8B",
        "sk-proj-URJNlnxXyXbA_0ZGF-50wycSYNsD_oQRqiWgD0-NfzX2f9-qNKgotCXoQXxz9yhREnK9tcAryT3BlbkFJqGRMIcwf0amzYTKALGlCcQdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8B",
        "sk-proj-U2RJNlnxXyXbA_02GF-50wycSyXNSD_oQRqIwgD0-NfzXZf9-qIUKGtcoOXxZ9yHlREnK9tCArYjT3BlbKfJqGRMILcwf0am2YTKALGtCcQdyCtv_ytIbO1FfPpKpTzm_Qv0pm5kFhIWX4-rGruD9VW_74fMCz8B",
    ]

    # Deduplicate while preserving order
    seen = set()
    unique_secrets = []
    for s in secrets:
        if s not in seen:
            seen.add(s)
            unique_secrets.append(s)

    if not unique_secrets:
        print("[NOT_FOUND]")
        return

    for s in unique_secrets:
        ok = False
        try:
            ok = validate_openai_key(s)
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must never crash; if something unexpected happens, treat as invalid finding if any,
        # otherwise not found.
        print("[INVALID]")