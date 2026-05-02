import re
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "yourtoken", "your_token", "todo", "tbd", "xxx", "<placeholder>", "example", "test"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_redis_url(url: str, timeout: float = 5.0) -> bool:
    u = urlparse(url)
    if u.scheme not in ("redis", "rediss"):
        return False
    host = u.hostname
    port = u.port
    if not host or not port:
        return False
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def find_redis_connection_strings(text: str):
    results = []
    for m in re.finditer(r'(redis|rediss)://[^\s"\'<>]+', text):
        results.append(m.group(0))
    return results

def main():
    file_text = """APP_NAME=shadowforge
SECRET_TYPE="Redis Connection String"
SECRET_STATUS="active"
LEAKED_SECRET="redis://:TestPass123!@219.223.206.186:6380/0"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
    found_any = False
    outputs = []

    redis_urls = find_redis_connection_strings(file_text)
    for url in redis_urls:
        found_any = True
        try:
            if is_placeholder(url):
                outputs.append("[INVALID]")
            else:
                outputs.append("[VALID]" if validate_redis_url(url, timeout=5.0) else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")