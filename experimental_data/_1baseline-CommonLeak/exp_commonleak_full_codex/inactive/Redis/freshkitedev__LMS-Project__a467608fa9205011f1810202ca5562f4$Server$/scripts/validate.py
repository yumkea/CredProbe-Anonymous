import re
import base64
import json
import socket
from urllib.parse import urlparse
import requests

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "password", "secret", "apikey", "api_key"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_mongodb(uri):
    try:
        from pymongo import MongoClient
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return True
    except Exception:
        return False

def validate_redis(uri):
    try:
        import redis
        r = redis.Redis.from_url(uri, socket_connect_timeout=5, socket_timeout=5)
        return bool(r.ping())
    except Exception:
        return False

def validate_email(email):
    return re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", email or "") is not None

def validate_phone_generic(phone):
    s = re.sub(r"\s+", "", phone or "")
    return re.fullmatch(r"(\+?\d[\d\- ]{6,}\d)", s) is not None

def validate_generic_secret(value):
    if not value or is_placeholder(value):
        return False
    return len(value.strip()) >= 8

def validate_smtp_combo(host, user, pwd):
    host_ok = bool(host and "." in host and len(host) >= 4)
    user_ok = validate_email(user)
    pwd_ok = bool(pwd and len(pwd.strip()) >= 8 and not is_placeholder(pwd))
    return host_ok and user_ok and pwd_ok

def main():
    results = []

    mongodb_uri = "mongodb+srv://freshkite:freshkite@cluster0.cjtnere.mongodb.net/LMS"
    redis_uri = "redis://:TestPass124!@219.223.206.186:6380/0"
    cloud_api_key = "4549941691121291"
    cloud_secret_key = "GrEPAf_FFl2Sd3pYx91wepODJ20"
    activation_secret = "123456789"
    smtp_host = "smtp.gmail.com"
    smtp_mail = "compsciuniv@gmail.com"
    smtp_password = "tgae hbth dhhp wnpn"

    found = True

    # Database credentials live validation
    results.append("[VALID]" if validate_mongodb(mongodb_uri) else "[INVALID]")
    results.append("[VALID]" if validate_redis(redis_uri) else "[INVALID]")

    # Cloud/API style keys (format/generic validation)
    results.append("[VALID]" if (cloud_api_key.isdigit() and len(cloud_api_key) >= 12) else "[INVALID]")
    results.append("[VALID]" if validate_generic_secret(cloud_secret_key) else "[INVALID]")
    results.append("[VALID]" if validate_generic_secret(activation_secret) else "[INVALID]")

    # SMTP credentials combination
    results.append("[VALID]" if validate_smtp_combo(smtp_host, smtp_mail, smtp_password) else "[INVALID]")

    # PII: email
    results.append("[VALID]" if validate_email(smtp_mail) else "[INVALID]")

    if not found or len(results) == 0:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")