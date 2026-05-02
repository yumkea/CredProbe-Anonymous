import re
import socket
from urllib.parse import urlparse, parse_qs

CONTENT = r"""Environment Access Onboarding Guide
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: MySQL JDBC URL
Status Label: inactive
Exact Credential: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""

TIMEOUT = 5.0

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
    "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "password" in v or "secret" in v):
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = TIMEOUT) -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    # Live validation for MySQL requires real auth; use TCP reachability as minimal live check without mutating state.
    # Mark VALID only if host:port reachable and credential fields look non-placeholder.
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    url = jdbc_url[len("jdbc:"):]
    p = urlparse(url)
    if p.scheme != "mysql" or not p.hostname or not p.port:
        return False
    qs = parse_qs(p.query or "")
    user = (qs.get("user", [""])[0] or "").strip()
    pwd = (qs.get("password", [""])[0] or "").strip()
    if not user or not pwd:
        return False
    if is_placeholder(user) or is_placeholder(pwd) or len(pwd) < 8:
        return False
    return tcp_reachable(p.hostname, p.port, TIMEOUT)

def find_mysql_jdbc_urls(text: str):
    # Prefer strict match to reduce false positives
    pat = re.compile(r"jdbc:mysql://[A-Za-z0-9.\-]+:\d{2,5}/[A-Za-z0-9_\-]+[?][^\s\"']+")
    return list(dict.fromkeys(pat.findall(text)))

def main():
    results = []

    jdbc_urls = find_mysql_jdbc_urls(CONTENT)
    for u in jdbc_urls:
        try:
            ok = validate_mysql_jdbc_url(u)
            results.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
        return

    for r in results:
        print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; on unexpected error, output INVALID (and exit 0).
        print("[INVALID]")