import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

CONTENT = r"""Architecture Review
Project: ShadowForge
Secret Type: MySQL JDBC URL
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "todo", "tbd",
    "example", "test", "xxx", "<placeholder>", "placeholder", "default", "password"
}

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    t = s.strip().lower()
    if t in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", t or ""):
        return True
    if "your_" in t and ("key" in t or "token" in t or "secret" in t or "password" in t):
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    if not jdbc_url.lower().startswith("jdbc:mysql://"):
        return False
    url = jdbc_url[len("jdbc:"):]
    p = urlparse(url)
    if p.scheme != "mysql" or not p.hostname:
        return False
    port = p.port or 3306
    if not (1 <= int(port) <= 65535):
        return False
    qs = parse_qs(p.query, keep_blank_values=True)
    user = unquote(qs.get("user", [""])[0])
    pwd = unquote(qs.get("password", [""])[0])
    if not user or not pwd:
        return False
    if is_placeholder(user) or is_placeholder(pwd) or len(pwd.strip()) < 8:
        return False
    return tcp_reachable(p.hostname, int(port), timeout=5.0)

def extract_mysql_jdbc_urls(text: str):
    # Conservative: only grab explicit jdbc:mysql://... tokens up to whitespace
    urls = re.findall(r"jdbc:mysql://[^\s\"']+", text, flags=re.IGNORECASE)
    cleaned = []
    for u in urls:
        u = u.rstrip(").,;")
        cleaned.append(u)
    # Deduplicate preserving order
    seen = set()
    out = []
    for u in cleaned:
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out

def main():
    results = []
    jdbc_urls = extract_mysql_jdbc_urls(CONTENT)

    for u in jdbc_urls:
        try:
            ok = validate_mysql_jdbc_url(u)
            results.append("[VALID]" if ok else "[INVALID]")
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
        # Must not crash; avoid printing [ERROR]
        print("[INVALID]")