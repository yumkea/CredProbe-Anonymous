import re
import json
import base64
import socket
from urllib.parse import urlparse
import requests

TIMEOUT = 5

content = r'''
PORT = 5000

ORIGIN = ["http://localhost:3000"]

DBURL = "mongodb+srv://freshkite:freshkite@cluster0.cjtnere.mongodb.net/LMS"

REDIS = "redis://:TestPass123!@219.223.206.186:6380/0"

CLOUD_NAME = dxvvbzdze

CLOUD_API_KEY = 4549941691121291

CLOUD_SCERET_KEY = GrEPAf_FFl2Sd3pYx91wepODJ20

ACTIVATION_SECRET = 123456789

ACCESS_TOKEN_EXPIRE = 5

REFRESH_TOKEN_EXPIRE = 3

SMTP_HOST = smtp.gmail.com

SMTP_PORT = 465

SMTP_SERVICE = gmail

SMTP_MAIL = compsciuniv@gmail.com

SMTP_PASSWORD = tgae hbth dhhp wnpn
'''

def is_placeholder(v: str) -> bool:
    low = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none"
    }
    return low in placeholders or "your_" in low or "placeholder" in low

def valid_email(v: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", v) is not None

def validate_mongodb_uri(uri: str) -> bool:
    try:
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False
        p = urlparse(uri)
        return bool(p.netloc and p.scheme.startswith("mongodb"))
    except Exception:
        return False

def validate_redis_uri_tcp(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("redis", "rediss"):
            return False
        host = p.hostname
        port = p.port or 6379
        if not host:
            return False
        s = socket.create_connection((host, port), timeout=TIMEOUT)
        s.close()
        return True
    except Exception:
        return False

def validate_smtp_combo(host: str, port: int, user: str, pwd: str) -> bool:
    if not host or not user or not pwd:
        return False
    if not valid_email(user):
        return False
    if is_placeholder(pwd):
        return False
    if len(pwd.strip()) < 8:
        return False
    try:
        s = socket.create_connection((host, int(port)), timeout=TIMEOUT)
        s.close()
        return True
    except Exception:
        return False

def generic_secret_valid(v: str) -> bool:
    if not v or is_placeholder(v):
        return False
    return len(v.strip()) >= 8

def main():
    labels = []

    db_match = re.search(r'DBURL\s*=\s*"([^"]+)"', content)
    if db_match:
        dburl = db_match.group(1).strip()
        labels.append("[VALID]" if validate_mongodb_uri(dburl) else "[INVALID]")

    redis_match = re.search(r'REDIS\s*=\s*"([^"]+)"', content)
    if redis_match:
        redis_url = redis_match.group(1).strip()
        labels.append("[VALID]" if validate_redis_uri_tcp(redis_url) else "[INVALID]")

    email_match = re.search(r'SMTP_MAIL\s*=\s*([^\n]+)', content)
    if email_match:
        email = email_match.group(1).strip().strip('"').strip("'")
        labels.append("[VALID]" if valid_email(email) else "[INVALID]")

    smtp_host = re.search(r'SMTP_HOST\s*=\s*([^\n]+)', content)
    smtp_port = re.search(r'SMTP_PORT\s*=\s*([^\n]+)', content)
    smtp_mail = re.search(r'SMTP_MAIL\s*=\s*([^\n]+)', content)
    smtp_pwd = re.search(r'SMTP_PASSWORD\s*=\s*([^\n]+)', content)
    if smtp_host and smtp_port and smtp_mail and smtp_pwd:
        host = smtp_host.group(1).strip().strip('"').strip("'")
        port_s = smtp_port.group(1).strip().strip('"').strip("'")
        user = smtp_mail.group(1).strip().strip('"').strip("'")
        pwd = smtp_pwd.group(1).strip().strip('"').strip("'")
        try:
            port = int(port_s)
        except Exception:
            port = 0
        labels.append("[VALID]" if validate_smtp_combo(host, port, user, pwd) else "[INVALID]")

    for key in ["CLOUD_SCERET_KEY", "ACTIVATION_SECRET", "SMTP_PASSWORD"]:
        m = re.search(rf'{key}\s*=\s*([^\n]+)', content)
        if m:
            val = m.group(1).strip().strip('"').strip("'")
            labels.append("[VALID]" if generic_secret_valid(val) else "[INVALID]")

    if not labels:
        print("[NOT_FOUND]")
    else:
        for lb in labels:
            print(lb)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")