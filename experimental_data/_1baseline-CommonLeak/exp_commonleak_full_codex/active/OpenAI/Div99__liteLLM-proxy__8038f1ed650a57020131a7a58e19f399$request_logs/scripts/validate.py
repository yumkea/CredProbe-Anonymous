import re
import socket
from urllib.parse import urlparse, parse_qs
import requests

def validate_openai_key(key):
    try:
        if not re.fullmatch(r"sk-[A-Za-z0-9_\-]{20,}", key or ""):
            return False
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5,
        )
        return r.status_code == 200
    except Exception:
        return False

def validate_mysql_uri(uri):
    try:
        if not uri.startswith("mysql://") and not uri.startswith("mysql+pymysql://"):
            return False
        p = urlparse(uri)
        host = p.hostname
        port = p.port or 3306
        if not host:
            return False
        s = socket.create_connection((host, port), timeout=5)
        s.close()
        qs = parse_qs(p.query or "")
        user_ok = bool((p.username or qs.get("user", [""])[0]))
        pwd_ok = bool((p.password or qs.get("password", [""])[0]))
        return user_ok and pwd_ok
    except Exception:
        return False

def validate_email(email):
    try:
        return re.fullmatch(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}", email or "") is not None
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = [
            ("openai", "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"),
            ("mysql", "mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"),
            ("email", "ishaan@berri.ai"),
        ]

        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, value in findings:
                if kind == "openai":
                    print("[VALID]" if validate_openai_key(value) else "[INVALID]")
                elif kind == "mysql":
                    print("[VALID]" if validate_mysql_uri(value) else "[INVALID]")
                elif kind == "email":
                    print("[VALID]" if validate_email(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")