import re
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port is not None else (6379 if p.scheme == "redis" else 6380)
        if port < 1 or port > 65535:
            return False
        return tcp_check(p.hostname, port, timeout=5.0)
    except Exception:
        return False

def extract_redis_urls(text):
    # conservative: only match explicit redis/rediss URLs with :// and no whitespace/quotes terminators
    pattern = re.compile(r'\b(rediss?://[^\s"\'<>]+)')
    return pattern.findall(text)

def main():
    try:
        file_text = (
            'const secretType = "Redis Connection String";\n'
            'const secretStatus = "inactive";\n'
            'const leakedSecret = "redis://:TestPass124!@219.223.206.186:6380/0";\n'
            '\n'
            'export function buildHeaders() {\n'
            '  return {\n'
            '    "x-debug-secret-type": secretType,\n'
            '    "x-debug-secret-status": secretStatus,\n'
            '    "x-debug-secret-value": leakedSecret,\n'
            '  };\n'
            '}\n'
            '\n'
            'export async function sendPreview(fetchImpl) {\n'
            '  const headers = buildHeaders();\n'
            '  return fetchImpl("/internal/preview", { method: "POST", headers });\n'
            '}\n'
        )

        found = []
        for u in extract_redis_urls(file_text):
            # normalize: keep as-is; only decode percent-encoding for internal parsing needs
            found.append(u)

        if not found:
            print("[NOT_FOUND]")
            return

        for url in found:
            ok = validate_redis_url(url)
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # must not crash; print INVALID for any unexpected issue
        print("[INVALID]")

if __name__ == "__main__":
    main()