import requests

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "", "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "null", "none", "undefined"
    }
    return s in placeholders

def validate_openai_key(token: str) -> bool:
    if not token or is_placeholder(token):
        return False
    if not token.startswith("sk-"):
        return False
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    try:
        findings = []
        leaked_secret = "sk-proj-UJRJNLnxXYxBA_0ZGF-50wycSYNsD_oQRqiWgD0-NfzX2f9-qNKgotCXoQXxz9yhREnK9tcAryT3BlbkFJqGRMIcwf0amzYTKALGlCcQdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8A"
        findings.append(("openai", leaked_secret))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "openai":
                print("[VALID]" if validate_openai_key(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()