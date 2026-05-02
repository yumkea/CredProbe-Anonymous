import re
import requests

OPENAI_KEYS = [
    "sk-proj-URJNlnxXYXbA_0ZGF-50wycSYNsD_oQRqiWgD0-NfzX2f9-qNKgotCXoQXxz9yhREnK9tcAryT3BlbkFJqGRMIcwf0amzYTKALGlCcQdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8B",
    "sk-proj-U2RJNlnxXyXbA_02GF-50wycSyXNSD_oQRqIwgD0-NFzXZf9-qIKGtC0X0xZ9yHlREnK9tCArYjT3BlbKfJqGRMILcwf0am2YTKALGtCcQdyCtv_ytIbO1FrPfpkPtzm_Qv0pm5k-fhiWX4-rGruD9VW_74rMCz8B",
    "sk-proj-U2RJNlnxXyXbA_02GF-50wycSyXNSD_oQRqIwgD0-NfzXZf9-qIUKGtcoOXxZ9yHlREnK9tCArYjT3BlbKfJqGRMILcwf0am2YTKALGtCcQdyCtv_ytIbO1FfPpKpTzm_Qv0pm5kFhIWX4-rGruD9VW_74fMCz8B",
]

def is_placeholder(s: str) -> bool:
    s_low = s.strip().lower()
    placeholders = [
        "changeme", "change-me", "your_key_here", "your-key-here", "yourapikey", "your api key",
        "<placeholder>", "placeholder", "example", "test", "todo", "tbd", "xxx", "xxxxxxxx",
        "redacted", "sample", "dummy",
    ]
    return any(p in s_low for p in placeholders)

def looks_like_openai_key(k: str) -> bool:
    if not isinstance(k, str):
        return False
    k = k.strip()
    if is_placeholder(k):
        return False
    if not k.startswith("sk-"):
        return False
    if len(k) < 20:
        return False
    # allow common OpenAI key charset
    if not re.fullmatch(r"sk-[A-Za-z0-9_\-]+", k):
        return False
    return True

def validate_openai_key_live(k: str) -> bool:
    # Live validation per spec: call /v1/models
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {k}"},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # For other statuses (429, 5xx, network middleboxes), treat as invalid for audit determinism
        return False
    except Exception:
        return False

def main() -> None:
    try:
        found = []
        for k in OPENAI_KEYS:
            if looks_like_openai_key(k):
                found.append(k)

        if not found:
            print("[NOT_FOUND]")
            return

        for k in found:
            ok = validate_openai_key_live(k)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not raise; label as invalid on unexpected failure
        print("[INVALID]")

if __name__ == "__main__":
    main()