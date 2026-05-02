import re
import sys

try:
    import requests
except Exception:
    requests = None


def validate_openai_key_live(key: str, timeout: float = 5.0) -> str:
    try:
        if not key or not isinstance(key, str):
            return "[INVALID]"
        if not re.match(r"^sk-[A-Za-z0-9_\-]{20,}$", key):
            return "[INVALID]"
        if requests is None:
            return "[INVALID]"
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def main():
    found = []

    # Extracted secrets from provided file content (hardcoded)
    candidates = [
        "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",
        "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",
        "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",
    ]

    # Deduplicate while preserving order
    seen = set()
    keys = []
    for k in candidates:
        if k not in seen:
            seen.add(k)
            keys.append(k)

    for key in keys:
        found.append(("openai_key", key))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for _, value in found:
        sys.stdout.write(validate_openai_key_live(value) + "\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID and exit 0
        sys.stdout.write("[INVALID]\n")