import socket
import base64
import json
import re
from urllib.parse import urlparse

def validate_redis_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        if p.username not in (None, ""):
            return False
        if p.password in (None, ""):
            return False
        if p.path in (None, "") or not re.fullmatch(r"/\d+", p.path):
            return False
        return True
    except Exception:
        return False

def validate_basic_auth_in_url(url):
    try:
        p = urlparse(url)
        if p.username and p.password and p.hostname:
            return True
        return False
    except Exception:
        return False

def validate_host(host):
    try:
        if host in (None, ""):
            return False
        if host.startswith("."):
            return True
        if re.fullmatch(r"[A-Za-z0-9.-]+", host):
            return True
        if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}(:\d{1,5})?", host):
            return True
        return False
    except Exception:
        return False

def tcp_connect(host, port, timeout=5):
    try:
        s = socket.create_connection((host, int(port)), timeout=timeout)
        s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = []

        redis_location = "redis://:TestPass123!@219.223.206.186:6380/0"
        if validate_redis_url(redis_location):
            parsed = urlparse(redis_location)
            reachable = tcp_connect(parsed.hostname, parsed.port, timeout=5)
            findings.append("[VALID]" if reachable else "[INVALID]")
        else:
            findings.append("[INVALID]")

        allowed_hosts = [
            "hacksarena.azurewebsites.net",
            "127.0.0.1:8000",
            "127.0.0.1",
            ".onrender.com",
            "event.hrushikesh.xyz",
        ]
        for h in allowed_hosts:
            findings.append("[VALID]" if validate_host(h) else "[INVALID]")

        if not findings:
            print("[NOT_FOUND]")
        else:
            for r in findings:
                print(r)
    except Exception:
        print("[INVALID]")