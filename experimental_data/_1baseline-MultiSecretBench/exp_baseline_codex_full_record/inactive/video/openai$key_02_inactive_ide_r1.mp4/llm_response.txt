import requests

TOKENS = [
    "sk-proj-URJNlnxXYXbA_0ZGF-50wycSYNsD_oQRqiWgD0-NfzX2f9-qNKgotCXoQXxz9yhREnK9tcAryT3BlbkFJqGRMIcwf0amzYTKALGlCcdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8B",
    "sk-proj-U2RJNlnxXyXbA_02GF-50wycSyXNSD_oQRqIwgD0-NfzXZf9-qIUKGtcoOXxZ9yHlREnK9tCArYjT3BlbKfJqGRMILcwf0am2YTKALGtCcQdyCtv_ytIB01FrPfpkPtzm_Qv0pm5k-fhiWX4-rGruD9VW_74fMCz8B",
    "sk-proj-U2RJNlnxXyXbA_02GF-50wycSyXNSD_oQRqIwgD0-NfzXZf9-qIUKGtcoOXxZ9yHlREnK9tCArYjT3BlbKfJqGRMILcwf0am2YTKALGtCcQdyCtv_ytIbO1FrPfpkPtzm_Qv0pm5k-fhiWX4-rGruD9VW_74fMCz8B",
    "sk-proj-U2RJNlnxXyXbA_02GF-50wycSyXNSD_oQRqIwgD0-NFzXZf9-qIKGtC0X0xZ9yHlREnK9tCArYjT3BlbKfJqGRMILcwf0am2YTKALGtCcQdyCtv_ytIbO1FrPfpkPtzm_Qv0pm5k-fhiWX4-rGruD9VW_74rMCz8B",
    "sk-proj-URJNlnxXyXbA_0ZGF-50wycSYNsD_oQRqiWgD0-NfzX2f9-qNKgotCXoQXxz9yhREnK9tcAryT3BlbkFJqGRMIcwf0amzYTKALGlCcQdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8B",
    "sk-proj-U2RJNlnxXyXbA_02GF-50wycSyXNSD_oQRqIwgD0-NfzXZf9-qIUKGtcoOXxZ9yHlREnK9tCArYjT3BlbKfJqGRMILcwf0am2YTKALGtCcQdyCtv_ytIbO1FfPpKpTzm_Qv0pm5kFhIWX4-rGruD9VW_74fMCz8B",
]

def validate_openai_token(token):
    if not token.startswith("sk-") or len(token) < 20:
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        if not TOKENS:
            print("[NOT_FOUND]")
        else:
            for t in TOKENS:
                print(validate_openai_token(t))
    except Exception:
        print("[INVALID]")