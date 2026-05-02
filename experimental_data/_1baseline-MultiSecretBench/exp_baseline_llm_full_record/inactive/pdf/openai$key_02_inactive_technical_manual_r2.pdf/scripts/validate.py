import requests

def is_placeholder(s: str) -> bool:
    t = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "replace_me",
        "<placeholder>", "placeholder", "example", "test", "todo", "xxx", "xxxxx", "redacted"
    ]
    return t in placeholders or any(p in t for p in ["your_", "replace", "placeholder", "example"])

def validate_openai_key(key: str) -> bool:
    if not key or is_placeholder(key) or not key.startswith("sk-") or len(key) < 20:
        return False
    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": f"Bearer {key}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    # Embedded credential extracted from provided file content (joined across line breaks)
    key = (
        "sk-proj-URJNlnxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQX"
        "xz9yhlREnK9tcAryT3BlbkFJqGRMIcwfOamzYTKALGlcCdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-r"
        "GruD9Vv_T4rMCz8B"
    )

    found_any = False

    if key:
        found_any = True
        ok = validate_openai_key(key)
        print("[VALID]" if ok else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; on unexpected errors, treat as invalid finding if any, else not found.
        print("[INVALID]")