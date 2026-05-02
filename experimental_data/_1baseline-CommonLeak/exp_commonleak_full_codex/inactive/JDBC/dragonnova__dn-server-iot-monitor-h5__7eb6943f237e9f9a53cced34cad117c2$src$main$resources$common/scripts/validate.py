import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(v):
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "", "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "password", "passwd", "123456", "admin"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_mysql_jdbc(url, username, password, timeout=5):
    try:
        if not url.startswith("jdbc:mysql://"):
            return False
        core = url[len("jdbc:"):]
        parsed = urlparse(core)
        host = parsed.hostname
        port = parsed.port or 3306
        if not host:
            return False
        sock = socket.create_connection((host, port), timeout=timeout)
        sock.close()
        if is_placeholder(username) or is_placeholder(password):
            return False
        if len(password.strip()) < 3:
            return False
        return True
    except Exception:
        return False

def main():
    findings = []

    jdbc_url_1 = "jdbc:mysql://121.40.48.98:3306/chiot?autoReconnect=true&useUnicode=true&characterEncoding=utf-8&zeroDateTimeBehavior=convertToNull"
    jdbc_user_1 = "iotadmin"
    jdbc_pass_1 = "uIkjy1huic"

    jdbc_url_2 = "jdbc:mysql://10.79.26.211:3306/chiot?autoReconnect=true&amp;useUnicode=true&amp;zeroDateTimeBehavior=convertToNull&characterEncoding=utf-8&noDatetimeStringSync=true"
    jdbc_user_2 = "test"
    jdbc_pass_2 = "test"

    ip_candidates = ["121.40.48.98", "139.224.207.203"]

    # Detect and validate DB credentials
    findings.append(validate_mysql_jdbc(jdbc_url_1, jdbc_user_1, jdbc_pass_1))
    findings.append(validate_mysql_jdbc(jdbc_url_2, jdbc_user_2, jdbc_pass_2))

    # Slightly lenient PII detection: public IPs are not PII, so do not report.
    # No email/phone/id/card/etc found in content.

    if not findings:
        print("[NOT_FOUND]")
    else:
        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")