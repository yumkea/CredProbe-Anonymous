import re, sys, socket, base64
from urllib.parse import urlparse, parse_qs, unquote

def tcp_check(host, port, timeout=5):
    s = None
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        return True
    except Exception:
        return False
    finally:
        try:
            if s:
                s.close()
        except Exception:
            pass

def is_placeholder(val):
    if val is None:
        return True
    v = val.strip().lower()
    if v == "":
        return True
    placeholders = [
        "xxx", "xxxx", "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "todo", "tbd", "placeholder", "<placeholder>", "example", "sample", "test", "password", "pass",
        "secret", "token", "apikey", "api_key", "key"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "change" in v or "placeholder" in v:
        return True
    return False

def extract_jdbc_mysql(text):
    # Capture common jdbc:mysql://host:port/db?params
    pattern = re.compile(r"(jdbc:mysql://[^\s]+)", re.IGNORECASE)
    return pattern.findall(text)

def validate_mysql_jdbc(jdbc_url):
    # Prefer live validation: TCP connectivity to host:port
    # Parse: jdbc:mysql://host:port/db?user=...&password=...
    try:
        u = jdbc_url.strip()
        if not u.lower().startswith("jdbc:mysql://"):
            return False
        url = u[len("jdbc:"):]  # mysql://...
        parsed = urlparse(url)
        host = parsed.hostname
        port = parsed.port or 3306
        if not host:
            return False
        # If credentials look like placeholders, treat invalid even if port reachable
        qs = parse_qs(parsed.query)
        user = unquote(qs.get("user", [""])[0])
        pwd = unquote(qs.get("password", [""])[0])
        if user and is_placeholder(user):
            return False
        if pwd and is_placeholder(pwd):
            return False
        return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def main():
    try:
        file_text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this MySQL JDBC URL matches the runbook exactly:
jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
        findings = []

        jdbc_urls = extract_jdbc_mysql(file_text)
        for ju in jdbc_urls:
            findings.append(("mysql_jdbc", ju))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in findings:
            ok = False
            try:
                if kind == "mysql_jdbc":
                    ok = validate_mysql_jdbc(val)
                else:
                    ok = False
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

    except Exception:
        # Must not crash; print INVALID for any unexpected error
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()