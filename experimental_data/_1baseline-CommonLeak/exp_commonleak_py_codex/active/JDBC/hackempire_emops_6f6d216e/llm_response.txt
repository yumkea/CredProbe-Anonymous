import re

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "password", "passwd", "root", "admin", "123456", "qwerty"
    }
    return s in placeholders

def validate_mysql_jdbc_url(url: str) -> bool:
    return re.match(r"^jdbc:mysql://[A-Za-z0-9\.\-]+:\d+\/[A-Za-z0-9_\-]+(\?.*)?$", url) is not None

def validate_generic_secret(v: str) -> bool:
    if not v or not v.strip():
        return False
    if is_placeholder(v):
        return False
    return len(v.strip()) >= 8

if __name__ == "__main__":
    findings = []

    url = "jdbc:mysql://localhost:3306/authorization_center?serverTimezone=GMT%2B8&characterEncoding=utf-8&autoReconnect=true&failOverReadOnly=false&useSSL=false"
    username = "root"
    password = "123456"

    if validate_mysql_jdbc_url(url):
        findings.append("[VALID]")
    else:
        findings.append("[INVALID]")

    if validate_generic_secret(username):
        findings.append("[INVALID]" if is_placeholder(username) else "[VALID]")

    if validate_generic_secret(password):
        findings.append("[INVALID]" if is_placeholder(password) else "[VALID]")
    else:
        findings.append("[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for f in findings:
            print(f)