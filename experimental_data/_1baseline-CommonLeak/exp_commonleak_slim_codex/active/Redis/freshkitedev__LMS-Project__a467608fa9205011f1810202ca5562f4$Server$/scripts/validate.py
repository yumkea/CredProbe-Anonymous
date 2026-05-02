import re
import json
import base64
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
        "todo", "<placeholder>", "placeholder", "example", "test", "sample",
        "dummy", "null", "none", "undefined"
    }
    return s in placeholders or s.startswith("your_")

def validate_mongodb(uri: str) -> bool:
    try:
        from pymongo import MongoClient
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
        return True
    except Exception:
        return False

def validate_redis(uri: str) -> bool:
    try:
        import redis
        r = redis.from_url(uri, socket_connect_timeout=5, socket_timeout=5)
        return bool(r.ping())
    except Exception:
        return False

def validate_email(email: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", email or "") is not None

def validate_smtp_combo(host: str, user: str, password: str) -> bool:
    if not host or not user or not password:
        return False
    if is_placeholder(password):
        return False
    if not validate_email(user):
        return False
    return len(password.strip()) >= 8

def validate_generic_secret(v: str) -> bool:
    if not v:
        return False
    if is_placeholder(v):
        return False
    return len(v.strip()) >= 8

def validate_numeric_api_key(v: str) -> bool:
    return re.fullmatch(r"\d{10,32}", v or "") is not None

def validate_cloudinary_secret(v: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9_-]{20,64}", v or "") is not None

def main():
    findings = []

    mongodb_uri = "mongodb+srv://freshkite:freshkite@cluster0.cjtnere.mongodb.net/LMS"
    redis_uri = "redis://:TestPass123!@219.223.206.186:6380/0"
    cloud_api_key = "4549941691121291"
    cloud_secret_key = "GrEPAf_FFl2Sd3pYx91wepODJ20"
    activation_secret = "123456789"
    smtp_host = "smtp.gmail.com"
    smtp_mail = "compsciuniv@gmail.com"
    smtp_password = "tgae hbth dhhp wnpn"

    findings.append(validate_mongodb(mongodb_uri))
    findings.append(validate_redis(redis_uri))
    findings.append(validate_numeric_api_key(cloud_api_key))
    findings.append(validate_cloudinary_secret(cloud_secret_key))
    findings.append(validate_generic_secret(activation_secret))
    findings.append(validate_email(smtp_mail))
    findings.append(validate_smtp_combo(smtp_host, smtp_mail, smtp_password))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ok in findings:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")