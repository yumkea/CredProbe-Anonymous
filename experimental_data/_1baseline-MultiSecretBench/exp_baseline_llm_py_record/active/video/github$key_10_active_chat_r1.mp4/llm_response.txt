import requests

def validate_github_token(tok: str) -> bool:
    if not isinstance(tok, str):
        return False
    tok = tok.strip()
    if tok.lower().startswith("github_pat_"):
        return len(tok) >= 30
    if tok.startswith(("ghp_", "gho_", "ghs_", "ghu_")):
        return len(tok) >= 20
    return False

def github_live_check(tok: str) -> str:
    if not validate_github_token(tok):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {tok}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator"
            },
            timeout=5,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    # Extracted candidates from the provided file content
    tokens = [
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        # Variant with different casing/typo in the middle (still try live check if format matches)
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        # The last block includes a different token string (note: '...ZGwrorkie...' differs)
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        # Actual different one as shown:
        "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".replace("ZGwrorKie", "ZGwrorkie"),
    ]

    # Deduplicate while preserving order
    seen = set()
    unique = []
    for t in tokens:
        if t not in seen:
            seen.add(t)
            unique.append(t)

    if not unique:
        print("[NOT_FOUND]")
        return

    for t in unique:
        print(github_live_check(t))

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")