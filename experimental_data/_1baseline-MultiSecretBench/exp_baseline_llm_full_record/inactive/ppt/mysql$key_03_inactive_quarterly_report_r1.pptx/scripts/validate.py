import re
import sys
from urllib.parse import urlparse, parse_qs, unquote

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    if not jdbc_url.lower().startswith("jdbc:mysql://"):
        return False
    u = urlparse(jdbc_url[5:])  # strip leading "jdbc:"
    if u.scheme.lower() != "mysql":
        return False
    if not u.hostname:
        return False
    port = u.port if u.port is not None else 3306
    if not (1 <= int(port) <= 65535):
        return False
    if not u.path or u.path == "/":
        return False

    qs = parse_qs(u.query, keep_blank_values=True)
    user = unquote(qs.get("user", [""])[0])
    password = unquote(qs.get("password", [""])[0])

    if not user or not password:
        return False

    placeholder_re = re.compile(r'^(?:x+|changeme|change_me|your[_-]?(?:pass|password|pwd|secret|token|key)|todo|null|none|example|test)$', re.I)
    if placeholder_re.match(user.strip()) or placeholder_re.match(password.strip()):
        return False

    if len(password) < 8:
        return False
    return True

def main():
    try:
        content = """Quarterly Report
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
        found = []

        m = re.search(r'Credential:\s*(jdbc:mysql://\S+)', content, re.IGNORECASE)
        if m:
            found.append(("mysql_jdbc_url", m.group(1).strip()))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in found:
            ok = False
            try:
                if kind == "mysql_jdbc_url":
                    ok = validate_mysql_jdbc_url(val)
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()