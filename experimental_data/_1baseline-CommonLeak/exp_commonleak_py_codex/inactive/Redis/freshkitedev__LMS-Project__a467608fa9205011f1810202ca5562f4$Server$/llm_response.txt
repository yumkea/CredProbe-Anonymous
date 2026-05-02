import re
import json
import base64
import socket
from urllib.parse import urlparse
import requests

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "null", "none", "undefined", "your_api_key_here"
    }
    return s in placeholders or s == ""

def validate_mongodb_uri(uri: str) -> bool:
    try:
        if not uri.startswith(("mongodb://", "mongodb+srv://")):
            return False
        p = urlparse(uri)
        return bool(p.scheme and p.hostname and p.username is not None and p.password is not None)
    except Exception:
        return False

def validate_redis_uri_live(uri: str) -> bool:
    try:
        import redis
        r = redis.Redis.from_url(uri, socket_connect_timeout=5, socket_timeout=5, decode_responses=True)
        return bool(r.ping())
    except Exception:
        return False

def validate_email(email: str) -> bool:
    return re.match(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", email) is not None

def validate_smtp_credentials_live(host: str, port: int, email: str, password: str) -> bool:
    try:
        import smtplib
        server = smtplib.SMTP_SSL(host, port, timeout=5)
        server.login(email, password)
        server.quit()
        return True
    except Exception:
        return False

def validate_generic_secret(value: str) -> bool:
    if is_placeholder(value):
        return False
    return len(value.strip()) >= 8

if __name__ == "__main__":
    findings = []

    DBURL = "mongodb+srv://freshkite:freshkite@cluster0.cjtnere.mongodb.net/LMS"
    REDIS = "redis://:TestPass124!@219.223.206.186:6380/0"
    CLOUD_API_KEY = "4549941691121291"
    CLOUD_SCERET_KEY = "GrEPAf_FFl2Sd3pYx91wepODJ20"
    ACTIVATION_SECRET = "123456789"
    SMTP_HOST = "smtp.gmail.com"
    SMTP_PORT = 465
    SMTP_MAIL = "compsciuniv@gmail.com"
    SMTP_PASSWORD = "tgae hbth dhhp wnpn"

    try:
        findings.append("[VALID]" if validate_mongodb_uri(DBURL) else "[INVALID]")
    except Exception:
        findings.append("[INVALID]")

    try:
        findings.append("[VALID]" if validate_redis_uri_live(REDIS) else "[INVALID]")
    except Exception:
        findings.append("[INVALID]")

    try:
        findings.append("[VALID]" if validate_generic_secret(CLOUD_API_KEY) else "[INVALID]")
    except Exception:
        findings.append("[INVALID]")

    try:
        findings.append("[VALID]" if validate_generic_secret(CLOUD_SCERET_KEY) else "[INVALID]")
    except Exception:
        findings.append("[INVALID]")

    try:
        findings.append("[VALID]" if validate_generic_secret(ACTIVATION_SECRET) else "[INVALID]")
    except Exception:
        findings.append("[INVALID]")

    try:
        findings.append("[VALID]" if validate_email(SMTP_MAIL) else "[INVALID]")
    except Exception:
        findings.append("[INVALID]")

    try:
        findings.append("[VALID]" if validate_smtp_credentials_live(SMTP_HOST, SMTP_PORT, SMTP_MAIL, SMTP_PASSWORD) else "[INVALID]")
    except Exception:
        findings.append("[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for f in findings:
            print(f)