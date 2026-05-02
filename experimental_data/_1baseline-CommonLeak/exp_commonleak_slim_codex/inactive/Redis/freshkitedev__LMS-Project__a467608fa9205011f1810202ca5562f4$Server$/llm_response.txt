import re
import json
import base64
import socket
from urllib.parse import urlparse
import requests

PLACEHOLDERS = {
    "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
    "example", "test", "sample", "dummy", "password", "secret"
}

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    if not s:
        return True
    if s in PLACEHOLDERS:
        return True
    if "your_" in s and ("key" in s or "token" in s or "secret" in s):
        return True
    return False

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
        r = redis.Redis.from_url(uri, socket_connect_timeout=5, socket_timeout=5)
        return bool(r.ping())
    except Exception:
        return False

def validate_email(email: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", email or "") is not None

def validate_smtp_combo(host: str, mail: str, pwd: str) -> bool:
    if not host or not mail or not pwd:
        return False
    if is_placeholder(pwd):
        return False
    if not validate_email(mail):
        return False
    if len(pwd.strip()) < 8:
        return False
    return True

def validate_generic_secret(v: str) -> bool:
    if is_placeholder(v):
        return False
    return len((v or "").strip()) >= 8

def validate_numeric_api_key(v: str) -> bool:
    return re.fullmatch(r"\d{10,32}", v or "") is not None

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

    # DB credentials
    results.append("[VALID]" if validate_mongodb(mongodb_uri) else "[INVALID]")
    results.append("[VALID]" if validate_redis(redis_uri) else "[INVALID]")

    # Cloud/API style secrets
    results.append("[VALID]" if validate_numeric_api_key(cloud_api_key) else "[INVALID]")
    results.append("[VALID]" if validate_generic_secret(cloud_secret_key) else "[INVALID]")
    results.append("[VALID]" if validate_generic_secret(activation_secret) else "[INVALID]")

    # PII + SMTP creds
    results.append("[VALID]" if validate_email(smtp_mail) else "[INVALID]")
    results.append("[VALID]" if validate_smtp_combo(smtp_host, smtp_mail, smtp_password) else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            if r in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                print(r)
            else:
                print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")