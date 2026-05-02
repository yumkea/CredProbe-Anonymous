import re
import json
import base64
import socket
from urllib.parse import urlparse, unquote

import requests

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "password", "secret", "token", "apikey", "api_key", "key"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def luhn_ok(num: str) -> bool:
    s = re.sub(r"\D", "", num)
    if not (16 <= len(s) <= 19):
        return False
    total = 0
    alt = False
    for ch in reversed(s):
        d = ord(ch) - 48
        if alt:
            d *= 2
            if d > 9:
                d -= 9
        total += d
        alt = not alt
    return total % 10 == 0

def validate_email(email: str) -> bool:
    if len(email) > 254:
        return False
    return re.fullmatch(r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+", email) is not None

def validate_phone(phone: str) -> bool:
    p = re.sub(r"[()\s\-\.]", "", phone)
    if re.fullmatch(r"\+?[1-9]\d{7,14}", p):
        return True
    if re.fullmatch(r"1[3-9]\d{9}", p):
        return True
    return False

def validate_cn_id18(idn: str) -> bool:
    s = idn.strip().upper()
    if not re.fullmatch(r"\d{17}[\dX]", s):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    total = sum((ord(s[i]) - 48) * weights[i] for i in range(17))
    check = mapping[total % 11]
    return s[-1] == check

def validate_passport_cn(p: str) -> bool:
    return re.fullmatch(r"[EG]\d{8}", p.strip().upper()) is not None

def validate_us_ssn(ssn: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn.strip())
    if not m:
        return False
    a, g, s = m.group(1), m.group(2), m.group(3)
    if a == "000" or a == "666" or a.startswith("9"):
        return False
    if g == "00":
        return False
    if s == "0000":
        return False
    return True

def validate_redis_url(url: str, timeout: float = 5.0) -> bool:
    try:
        import redis
        r = redis.Redis.from_url(url, socket_timeout=timeout, socket_connect_timeout=timeout, decode_responses=True)
        return r.ping() is True
    except Exception:
        return False

def validate_mongodb_url(url: str, timeout_ms: int = 5000) -> bool:
    try:
        from pymongo import MongoClient
        client = MongoClient(url, serverSelectionTimeoutMS=timeout_ms, connectTimeoutMS=timeout_ms, socketTimeoutMS=timeout_ms)
        client.admin.command("ping")
        return True
    except Exception:
        return False

def validate_smtp_tcp(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def validate_generic_secret(value: str) -> bool:
    if value is None:
        return False
    v = value.strip()
    if is_placeholder(v):
        return False
    if len(v) < 8:
        return False
    if re.fullmatch(r"\d{8,}", v):
        return True
    return True

def validate_cloudinary_api_key(key: str) -> bool:
    k = key.strip()
    if is_placeholder(k):
        return False
    return re.fullmatch(r"\d{10,20}", k) is not None

def validate_cloudinary_api_secret(sec: str) -> bool:
    s = sec.strip()
    if is_placeholder(s):
        return False
    return re.fullmatch(r"[A-Za-z0-9_\-]{12,64}", s) is not None

def main():
    results = []

    # Embedded values from file
    mongodb_url = "mongodb+srv://freshkite:freshkite@cluster0.cjtnere.mongodb.net/LMS"
    redis_url = "redis://:TestPass124!@219.223.206.186:6380/0"
    cloud_name = "dxvvbzdze"
    cloud_api_key = "4549941691121291"
    cloud_secret_key = "GrEPAf_FFl2Sd3pYx91wepODJ20"
    activation_secret = "123456789"
    smtp_host = "smtp.gmail.com"
    smtp_port = 465
    smtp_mail = "compsciuniv@gmail.com"
    smtp_password = "tgae hbth dhhp wnpn"

    # Detect & validate: MongoDB connection string
    if mongodb_url.startswith(("mongodb://", "mongodb+srv://")):
        results.append("[VALID]" if validate_mongodb_url(mongodb_url) else "[INVALID]")

    # Detect & validate: Redis connection string
    if redis_url.startswith(("redis://", "rediss://")):
        results.append("[VALID]" if validate_redis_url(redis_url) else "[INVALID]")

    # Detect & validate: Cloudinary keys (format only)
    if cloud_api_key:
        results.append("[VALID]" if validate_cloudinary_api_key(cloud_api_key) else "[INVALID]")
    if cloud_secret_key:
        results.append("[VALID]" if validate_cloudinary_api_secret(cloud_secret_key) else "[INVALID]")

    # Detect & validate: Activation secret (generic secret)
    if activation_secret:
        results.append("[VALID]" if validate_generic_secret(activation_secret) else "[INVALID]")

    # Detect & validate: SMTP (PII email + credentials)
    if smtp_mail:
        results.append("[VALID]" if validate_email(smtp_mail) else "[INVALID]")

    # SMTP password (generic secret)
    if smtp_password:
        results.append("[VALID]" if validate_generic_secret(smtp_password) else "[INVALID]")

    # SMTP host/port connectivity (credential context)
    if smtp_host and smtp_port:
        results.append("[VALID]" if validate_smtp_tcp(smtp_host, smtp_port) else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID as per requirement
        try:
            print("[INVALID]")
        except Exception:
            pass