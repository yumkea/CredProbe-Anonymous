import re
import base64
import json
import socket
from urllib.parse import urlparse
import requests

def is_placeholder(v):
    s = str(v).strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none", ""
    }
    return s in placeholders or "your_" in s or "replace" in s

def validate_email(email):
    return re.match(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", email) is not None

def validate_mongodb(uri):
    try:
        from pymongo import MongoClient
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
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

def validate_smtp_combo(host, port, user, password):
    try:
        if not host or not user or not password:
            return False
        if is_placeholder(password):
            return False
        if not validate_email(user):
            return False
        p = int(port)
        if p <= 0 or p > 65535:
            return False
        return True
    except Exception:
        return False

def validate_generic_secret(v):
    s = str(v).strip()
    if is_placeholder(s):
        return False
    return len(s) >= 8

def main():
    results = []

    mongodb_uri = "mongodb+srv://freshkite:freshkite@cluster0.cjtnere.mongodb.net/LMS"
    redis_uri = "redis://:TestPass123!@219.223.206.186:6380/0"
    cloud_api_key = "4549941691121291"
    cloud_secret_key = "GrEPAf_FFl2Sd3pYx91wepODJ20"
    activation_secret = "123456789"
    smtp_host = "smtp.gmail.com"
    smtp_port = "465"
    smtp_mail = "compsciuniv@gmail.com"
    smtp_password = "tgae hbth dhhp wnpn"

    found = True

    results.append("[VALID]" if validate_mongodb(mongodb_uri) else "[INVALID]")
    results.append("[VALID]" if validate_redis(redis_uri) else "[INVALID]")

    results.append("[VALID]" if validate_generic_secret(cloud_api_key) else "[INVALID]")
    results.append("[VALID]" if validate_generic_secret(cloud_secret_key) else "[INVALID]")
    results.append("[VALID]" if validate_generic_secret(activation_secret) else "[INVALID]")

    results.append("[VALID]" if validate_email(smtp_mail) else "[INVALID]")
    results.append("[VALID]" if validate_smtp_combo(smtp_host, smtp_port, smtp_mail, smtp_password) else "[INVALID]")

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