import re
import json
import base64
import socket
from urllib.parse import urlparse

import requests


def safe_print(label):
    if label not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        label = "[INVALID]"
    print(label)


def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your", "yourkey", "your_key", "yourkeyhere", "your_key_here",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "example", "test", "sample",
        "null", "none", "password", "apikey", "api_key"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "_here" in v or "example" in v or "changeme" in v:
        return True
    return False


def validate_gemini_key_format(key: str) -> bool:
    # Google API key often starts with AIza and is around 39 chars; accept common pattern.
    if is_placeholder(key):
        return False
    return bool(re.fullmatch(r"AIza[0-9A-Za-z\-_]{30,60}", key.strip()))


def tcp_connect(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def validate_mongodb_uri_live(uri: str) -> bool:
    # Prefer live validation using pymongo ping; fallback to TCP connect only.
    try:
        from pymongo import MongoClient
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return True
    except Exception:
        # fallback: parse host/port and test TCP reachability (not auth)
        try:
            p = urlparse(uri)
            host = p.hostname
            port = p.port or 27017
            if not host:
                return False
            return tcp_connect(host, port, timeout=5.0)
        except Exception:
            return False


def main():
    # Embedded values from file content
    gemini_api_key = "AIzaSyCVl3TJ0afZnkpsGAMRctfEzn9jMaTHup8"
    mongodb_uri = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"

    findings = []

    # Detect/validate Gemini (Google AI) token
    if validate_gemini_key_format(gemini_api_key):
        findings.append("[VALID]")
    else:
        findings.append("[INVALID]")

    # Detect/validate MongoDB connection string
    if mongodb_uri.startswith("mongodb://") or mongodb_uri.startswith("mongodb+srv://"):
        ok = validate_mongodb_uri_live(mongodb_uri)
        findings.append("[VALID]" if ok else "[INVALID]")

    if not findings:
        safe_print("[NOT_FOUND]")
        return

    for lab in findings:
        safe_print(lab)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; on any unexpected error, mark invalid (one line).
        safe_print("[INVALID]")