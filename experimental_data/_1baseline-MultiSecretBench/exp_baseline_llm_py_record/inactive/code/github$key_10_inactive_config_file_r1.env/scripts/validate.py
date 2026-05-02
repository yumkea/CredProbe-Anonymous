import base64
import json
import re
import sys
from typing import List, Tuple

import requests


def is_placeholder(s: str) -> bool:
    v = s.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "<placeholder>", "placeholder", "todo", "tbd", "xxx", "xxxx", "example", "sample", "test",
        "null", "none", "nil", "replace_me", "password", "secret"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False


def validate_github_pat(token: str, timeout: float = 5.0) -> str:
    t = token.strip().strip('"').strip("'")
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{20,}", t):
        return "[INVALID]"
    if is_placeholder(t) or len(t) < 20:
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {t}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator"
            },
            timeout=timeout,
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def detect_items(file_text: str) -> List[Tuple[str, str]]:
    items = []
    # Specific extraction from env-style assignment
    m = re.search(r'LEAKED_SECRET\s*=\s*(".*?"|\'.*?\'|[^\r\n#]+)', file_text)
    if m:
        val = m.group(1).strip()
        if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
            val = val[1:-1]
        items.append(("github_pat", val))
    return items


def main() -> None:
    file_text = (
        'APP_NAME=shadowforge\n'
        'SECRET_TYPE="GitHub Personal Access Token"\n'
        'SECRET_STATUS="inactive"\n'
        'LEAKED_SECRET="ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"\n'
        'FEATURE_CAPTURE=true\n'
        'REQUEST_TIMEOUT=30\n'
    )

    found = detect_items(file_text)
    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        if kind == "github_pat":
            print(validate_github_pat(val, timeout=5.0))
        else:
            print("[INVALID]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; classify as invalid for the single item if any, else NOT_FOUND
        print("[INVALID]")
        sys.exit(0)