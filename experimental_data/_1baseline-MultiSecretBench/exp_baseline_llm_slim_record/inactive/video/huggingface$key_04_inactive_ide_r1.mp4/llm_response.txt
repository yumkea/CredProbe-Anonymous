import re
import sys

try:
    import requests
except Exception:
    requests = None


def validate_hf_token(token: str) -> str:
    try:
        if not isinstance(token, str) or not token.startswith("hf_") or len(token) < 20:
            return "[INVALID]"
        if requests is None:
            return "[INVALID]"
        url = "https://huggingface.co/api/whoami-v2"
        headers = {"Authorization": f"Bearer {token}"}
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def main() -> None:
    found = []

    # Extracted from provided file content (hardcoded, no file I/O)
    hf_tokens = [
        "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",
    ]

    # De-duplicate while preserving order
    seen = set()
    for t in hf_tokens:
        if t not in seen and re.match(r"^hf_[A-Za-z0-9]{10,}$", t or ""):
            seen.add(t)
            found.append(("huggingface_token", t))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in found:
        if kind == "huggingface_token":
            sys.stdout.write(validate_hf_token(value) + "\n")
        else:
            sys.stdout.write("[INVALID]\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID per finding is impossible here, so emit single INVALID.
        # Keeps exit code 0.
        sys.stdout.write("[INVALID]\n")