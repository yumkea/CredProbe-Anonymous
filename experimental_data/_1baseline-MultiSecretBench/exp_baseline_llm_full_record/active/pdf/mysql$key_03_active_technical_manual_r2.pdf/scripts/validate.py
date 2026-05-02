import re
import sys
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    if not isinstance(jdbc_url, str) or not jdbc_url.startswith("jdbc:mysql://"):
        return False
    try:
        url = jdbc_url[len("jdbc:"):]
        u = urlparse(url)
        if u.scheme != "mysql":
            return False
        if not u.hostname or not u.port or not u.path or u.path == "/":
            return False
        qs = parse_qs(u.query, keep_blank_values=True)
        user = (qs.get("user", [""])[0] or "").strip()
        pwd = (qs.get("password", [""])[0] or "").strip()
        if not user or not pwd:
            return False
        if len(user) < 1 or len(pwd) < 1:
            return False
        if len(pwd) < 8:
            return False
        return True
    except Exception:
        return False

def main():
    results = []
    content = (
        "Service Configuration Manual\n"
        "Context\n"
        "This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context\n"
        "while preserving a single exact credential string for verification.\n"
        "Credential Snapshot\n"
        "Secret Type: MySQL JDBC URL\n"
        "Status Label: active\n"
        "Exact Credential: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!\n"
        "Handling Notes\n"
        "The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that\n"
        "the exact value matches the source list without truncation, mutation, or substitution.\n"
        "Operational Notes\n"
        "After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the\n"
        "embedded string. This paragraph exists to make the document look natural and prevent the secret from\n"
        "appearing in isolation.\n"
    )

    jdbc_candidates = re.findall(r"\bjdbc:mysql://[^\s\"']+", content)
    for cand in jdbc_candidates:
        try:
            if validate_mysql_jdbc_url(cand):
                results.append("[VALID]")
            else:
                results.append("[INVALID]")
        except Exception:
            results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)