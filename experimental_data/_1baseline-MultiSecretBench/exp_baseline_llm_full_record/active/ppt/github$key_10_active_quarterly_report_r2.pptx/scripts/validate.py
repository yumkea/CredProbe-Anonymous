import re
import sys
import base64
import json
import requests

FILE_TEXT = """Quarterly Report
Project: ShadowForge
Secret Type: GitHub Personal Access Token
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: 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
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""

TIMEOUT = 5


def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "todo", "tbd", "example", "sample", "test", "xxx", "xxxxx", "<placeholder>",
        "replace_me", "replace-me", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your" in v and "key" in v:
        return True
    return False


def validate_github_pat(token: str) -> str:
    try:
        if is_placeholder(token):
            return "[INVALID]"
        if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{20,}", token):
            return "[INVALID]"
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "internal-audit-validator"
        }
        r = requests.get("https://api.github.com/user", headers=headers, timeout=TIMEOUT)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def extract_github_tokens(text: str):
    tokens = set()
    for m in re.finditer(r"\b(ghp|gho|ghs)_[A-Za-z0-9]{30,}\b", text):
        tokens.add(m.group(0))
    for m in re.finditer(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b", text):
        tokens.add(m.group(0))
    return list(tokens)


def main():
    try:
        found = []
        gh_tokens = extract_github_tokens(FILE_TEXT)
        for t in gh_tokens:
            found.append(("github_pat", t))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in found:
            if kind == "github_pat":
                sys.stdout.write(validate_github_pat(val) + "\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass


if __name__ == "__main__":
    main()