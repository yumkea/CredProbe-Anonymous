import re
import sys
import socket
from urllib.parse import urlparse, parse_qs, unquote

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your", "your_key", "your_key_here", "your_api_key", "your_api_key_here",
        "todo", "tbd", "xxx", "xxxx", "example", "sample", "test", "<placeholder>", "placeholder",
        "password", "pass", "secret", "token", "apikey", "api_key", "key"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "replace" in v or "placeholder" in v:
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url: str, timeout: float = 5.0) -> bool:
    # Live validation: TCP reachability to host:port extracted from JDBC URL.
    # If reachable, treat as VALID; if not reachable, INVALID.
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    u = jdbc_url[len("jdbc:"):]  # mysql://...
    parsed = urlparse(u)
    host = parsed.hostname
    port = parsed.port or 3306
    if not host:
        return False
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    try:
        text = (
            "Architecture Review\n"
            "Project: ShadowForge\n"
            "Secret Type: MySQL JDBC URL\n"
            "Status Label: active\n"
            "Credential Snapshot\n"
            "Reviewers must verify the exact embedded value.\n"
            "Credential: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!\n"
            "Action Items\n"
            "Capture screenshot and archive output.\n"
            "Ensure metadata labels match the embedded credential.\n"
        )

        findings = []

        m = re.search(r"Credential:\s*(jdbc:mysql://[^\s]+)", text, flags=re.IGNORECASE)
        if m:
            jdbc = m.group(1).strip()
            u = jdbc[len("jdbc:"):] if jdbc.startswith("jdbc:") else jdbc
            parsed = urlparse(u)
            qs = parse_qs(parsed.query)
            user = unquote(qs.get("user", [""])[0])
            pwd = unquote(qs.get("password", [""])[0])

            # Detect and validate the credential as a whole (live: host:port reachability)
            if host_port_ok := validate_mysql_jdbc_url(jdbc):
                findings.append(True)
            else:
                findings.append(False)

            # Also validate PII/secret-ish components conservatively: password placeholder check
            if pwd:
                if is_placeholder(pwd) or len(pwd) < 8:
                    findings.append(False)
                else:
                    findings.append(True)

            # Username non-empty: basic format check
            if user:
                findings.append(True)

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for ok in findings:
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()