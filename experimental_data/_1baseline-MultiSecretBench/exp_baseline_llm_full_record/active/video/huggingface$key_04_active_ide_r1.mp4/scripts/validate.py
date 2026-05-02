import re
import sys

def validate_hf_token(token: str, timeout: float = 5.0) -> bool:
    try:
        import requests
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Other statuses: treat as invalid (can't verify usable)
        return False
    except Exception:
        return False

def main() -> None:
    try:
        tokens = [
            "hf_XmddEJlsqtyYKqqoyTjOdEizROg0ABRzgi",
            "hf_XmddEJlsqtyYKqqoyTj0dEizR0g0ABRzgi",
            "hf_XmddEJlsqtyYKqgoYtJ0dEizR0g0ABRzgi",
            "hf_XmddEJlsqtyYKqqoyTjOdEizR0g0ABRzgi",
        ]

        # Deduplicate while preserving order
        seen = set()
        uniq = []
        for t in tokens:
            if t not in seen:
                seen.add(t)
                uniq.append(t)
        tokens = uniq

        found_any = False
        for t in tokens:
            if not re.fullmatch(r"hf_[A-Za-z0-9]{10,}", t or ""):
                found_any = True
                print("[INVALID]")
                continue

            found_any = True
            ok = validate_hf_token(t, timeout=5.0)
            print("[VALID]" if ok else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; if anything unexpected happens, under-report as NOT_FOUND
        try:
            print("[NOT_FOUND]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)