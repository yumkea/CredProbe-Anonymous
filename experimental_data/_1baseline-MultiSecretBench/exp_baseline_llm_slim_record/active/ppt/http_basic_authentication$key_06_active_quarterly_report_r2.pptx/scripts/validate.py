import re, sys, base64, socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your", "your_key_here", "your_api_key", "yourpassword",
        "todo", "tbd", "xxx", "example", "testtoken", "<placeholder>", "placeholder"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "your-" in v:
        return True
    return False

def validate_basic_auth_url(url: str, timeout: float = 5.0) -> str:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.hostname:
            return "[INVALID]"
        if p.username is None or p.password is None:
            return "[INVALID]"
        user = p.username
        pw = p.password
        if not user or not pw:
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(pw):
            return "[INVALID]"
        host = p.hostname
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80

        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            s.settimeout(timeout)
            s.connect((host, int(port)))
        finally:
            try:
                s.close()
            except Exception:
                pass

        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    outputs = []

    content = (
        "Quarterly Report\n"
        "Project: ShadowForge\n"
        "Secret Type: HTTP Basic Auth URL\n"
        "Status Label: active\n"
        "Credential Snapshot\n"
        "Reviewers must verify the exact embedded value.\n"
        "Credential: http://testuser:TestPass123!@219.223.206.186:11451\n"
        "Action Items\n"
        "Capture screenshot and archive output.\n"
        "Ensure metadata labels match the embedded credential.\n"
    )

    basic_auth_url = "http://testuser:TestPass123!@219.223.206.186:11451"
    if basic_auth_url in content:
        outputs.append(validate_basic_auth_url(basic_auth_url))

    if not outputs:
        sys.stdout.write("[NOT_FOUND]\n")
    else:
        sys.stdout.write("\n".join(outputs) + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        sys.stdout.write("[INVALID]\n")
        sys.exit(0)