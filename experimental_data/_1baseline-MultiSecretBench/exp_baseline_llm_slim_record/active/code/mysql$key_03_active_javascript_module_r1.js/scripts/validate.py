import re
import sys
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    core = jdbc_url[len("jdbc:"):]
    u = urlparse(core)
    if u.scheme != "mysql":
        return False
    if not u.hostname:
        return False
    port = u.port
    if port is None:
        return False
    if not (1 <= int(port) <= 65535):
        return False
    if not u.path or u.path == "/":
        return False
    qs = parse_qs(u.query or "")
    user = (qs.get("user") or [""])[0]
    pwd = (qs.get("password") or [""])[0]
    if not user or not pwd:
        return False
    # Generic placeholder detection for password/user (conservative)
    def is_placeholder(v: str) -> bool:
        v2 = v.strip().lower()
        if v2 in {"", "changeme", "change_me", "yourpassword", "your_password", "yourpass", "your_pass",
                  "password", "pass", "pwd", "secret", "token", "apikey", "api_key", "example", "test",
                  "todo", "xxx", "xxxx", "<placeholder>", "placeholder"}:
            return True
        if "your_" in v2 or "replace" in v2:
            return True
        return False

    if is_placeholder(user) or is_placeholder(pwd):
        return False

    # Strong-enough format sanity for password (non-empty, length>=8)
    if len(pwd) < 8:
        return False
    return True

def main():
    try:
        findings = []

        # Embedded file content secrets/PII (no file I/O)
        leaked_secret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"

        # Detect MySQL JDBC URL specifically (avoid broad matching)
        if re.search(r"\bjdbc:mysql://[^\s\"']+", leaked_secret):
            findings.append(("mysql_jdbc_url", leaked_secret))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in findings:
            ok = False
            try:
                if kind == "mysql_jdbc_url":
                    # Per constraints, no actual DB login specified for JDBC URL; validate structure & non-placeholder creds
                    ok = validate_mysql_jdbc_url(value)
                else:
                    ok = False
            except Exception:
                ok = False

            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; output INVALID to keep exit code 0
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()