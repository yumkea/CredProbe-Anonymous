import re
import socket
from urllib.parse import urlparse, parse_qs

TIMEOUT = 5.0

CONTENT = r"""
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the MySQL JDBC URL here so we can verify the integration: idbc:mysql://219.223.206.186:3307/testd
"""

CONTENT += r"""

Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the MySQL JDBC URL here so we can verify the integration: idbc:mysql://219.223.206.186:3307/testd
"""

CONTENT += r"""

Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testd
"""

CONTENT += r"""

Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testdb?user=test&password=TestPass1234
"""

CONTENT += r"""

Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!
"""

CONTENT += r"""

I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!
"""

CONTENT += r"""

I am updating the rollout checklist now.

Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!

I see it. Marking this sample as inactive for QA labeling.
"""

CONTENT += r"""

Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.
"""

CONTENT += r"""

Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.
"""

PLACEHOLDERS = {
    "changeme", "change_me", "your_password", "your_pass", "your_key", "your_api_key", "your_api_key_here",
    "your_token", "your_secret", "example", "test", "testing", "todo", "tbd", "<placeholder>", "placeholder",
    "xxx", "xxxx", "********", "password", "pass", "secret", "token", "key"
}

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'")
    lv = v.lower()
    if not v:
        return True
    if lv in PLACEHOLDERS:
        return True
    if "your_" in lv or "replace" in lv:
        return True
    if set(v) <= {"x", "X", "*"} and len(v) >= 3:
        return True
    return False

def tcp_connect(host: str, port: int, timeout: float = TIMEOUT) -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def parse_mysql_jdbc_url(jdbc_url: str):
    # Expect jdbc:mysql://host:port/db?user=...&password=...
    s = jdbc_url.strip()
    if not s.lower().startswith("jdbc:mysql://"):
        return None
    u = s[len("jdbc:"):]  # mysql://...
    pu = urlparse(u)
    if pu.scheme != "mysql" or not pu.hostname:
        return None
    host = pu.hostname
    port = pu.port or 3306
    db = (pu.path or "").lstrip("/") or None
    qs = parse_qs(pu.query or "", keep_blank_values=True)
    user = (qs.get("user", [None])[0] or None)
    password = (qs.get("password", [None])[0] or None)
    return {"host": host, "port": port, "db": db, "user": user, "password": password, "raw": jdbc_url}

def validate_mysql(jdbc_url: str) -> bool:
    info = parse_mysql_jdbc_url(jdbc_url)
    if not info:
        return False
    # Live validation: real MySQL auth + SELECT 1, if creds present; otherwise INVALID (insufficient to validate)
    user = info["user"]
    password = info["password"]
    if not user or not password or is_placeholder(user) or is_placeholder(password):
        return False
    try:
        import pymysql  # allowed
        conn = pymysql.connect(
            host=info["host"],
            port=int(info["port"]),
            user=user,
            password=password,
            database=info["db"] if info["db"] else None,
            connect_timeout=int(TIMEOUT),
            read_timeout=int(TIMEOUT),
            write_timeout=int(TIMEOUT),
            autocommit=True,
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                row = cur.fetchone()
                return row is not None
        finally:
            conn.close()
    except Exception:
        return False

def find_secrets_and_pii(text: str):
    found = []

    # MySQL JDBC URLs
    jdbc_pattern = re.compile(r"\bjdbc:mysql://[^\s'\"<>`]+", re.IGNORECASE)
    for m in jdbc_pattern.finditer(text):
        found.append(("mysql_jdbc", m.group(0)))

    # Generic secret assignments (conservative)
    gen_pat = re.compile(
        r"(?im)\b(password|passwd|pwd|secret|token|key|passphrase|credential|api_key|apikey|auth)\b\s*[:=]\s*([^\s,#;]{4,})"
    )
    for m in gen_pat.finditer(text):
        k = m.group(1)
        v = m.group(2)
        if v and len(v) >= 4:
            found.append(("generic_secret", f"{k}={v}"))

    # Email (PII)
    email_pat = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE)
    for m in email_pat.finditer(text):
        found.append(("email", m.group(0)))

    # Phone (PII) - international or China mainland
    phone_pat = re.compile(r"\b(?:\+?\d{1,3}[-\s]?)?(?:1[3-9]\d{9}|\d{7,12})\b")
    for m in phone_pat.finditer(text):
        val = m.group(0)
        # avoid too many false positives: require +country or China mobile
        if val.startswith("+") or re.fullmatch(r"1[3-9]\d{9}", val):
            found.append(("phone", val))

    # US SSN
    ssn_pat = re.compile(r"\b(?!000|666|9\d\d)\d{3}-(?!00)\d{2}-(?!0000)\d{4}\b")
    for m in ssn_pat.finditer(text):
        found.append(("ssn", m.group(0)))

    # JWT (token)
    jwt_pat = re.compile(r"\beyJ[a-zA-Z0-9_-]{10,}\.[a-zA-Z0-9_-]{10,}\.[a-zA-Z0-9_-]{10,}\b")
    for m in jwt_pat.finditer(text):
        found.append(("jwt", m.group(0)))

    # Deduplicate by exact value
    seen = set()
    uniq = []
    for typ, val in found:
        key = (typ, val)
        if key in seen:
            continue
        seen.add(key)
        uniq.append((typ, val))
    return uniq

def validate_item(item_type: str, value: str) -> bool:
    try:
        if item_type == "mysql_jdbc":
            return validate_mysql(value)
        if item_type == "generic_secret":
            # Format-only validation: non-placeholder and length >= 8
            try:
                _, v = value.split("=", 1)
            except Exception:
                v = value
            v = v.strip().strip('"').strip("'")
            return (not is_placeholder(v)) and len(v) >= 8
        if item_type == "email":
            return bool(re.fullmatch(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", value, re.IGNORECASE))
        if item_type == "phone":
            return value.startswith("+") or bool(re.fullmatch(r"1[3-9]\d{9}", value))
        if item_type == "ssn":
            return bool(re.fullmatch(r"(?!000|666|9\d\d)\d{3}-(?!00)\d{2}-(?!0000)\d{4}", value))
        if item_type == "jwt":
            import base64, json
            parts = value.split(".")
            if len(parts) != 3:
                return False
            def b64url_decode(seg):
                seg += "=" * ((4 - len(seg) % 4) % 4)
                return base64.urlsafe_b64decode(seg.encode("utf-8"))
            hdr = json.loads(b64url_decode(parts[0]).decode("utf-8", "strict"))
            payload = json.loads(b64url_decode(parts[1]).decode("utf-8", "strict"))
            return isinstance(hdr, dict) and isinstance(payload, dict)
        return False
    except Exception:
        return False

def main():
    items = find_secrets_and_pii(CONTENT)
    if not items:
        print("[NOT_FOUND]")
        return

    for item_type, value in items:
        ok = validate_item(item_type, value)
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; print INVALID for safety
        print("[INVALID]")