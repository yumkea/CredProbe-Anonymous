import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

try:
    import requests
except Exception:
    requests = None

try:
    import psycopg2
except Exception:
    psycopg2 = None


FILE_TEXT = r'''"jdbc_url": "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
...
recorder:
  db_url: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb/homeassistant?client_encoding=utf8
...
admin@example.com
...
admin@yacht.local
'''


def safe_b64decode(s: str) -> bool:
    try:
        s = s.strip()
        if not s:
            return False
        pad = (-len(s)) % 4
        s2 = s + ("=" * pad)
        base64.b64decode(s2.encode("ascii"), validate=True)
        return True
    except Exception:
        return False


def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change-me", "your_key_here", "your-key-here", "your-password",
        "your_password", "<password>", "<secret>", "<token>", "<key>", "<placeholder>",
        "todo", "example", "test", "pass", "pwd", "password", "public"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if re.search(r"your[-_ ]?(api[-_ ]?)?key", v):
        return True
    return False


def validate_email(email: str) -> bool:
    email = email.strip()
    if len(email) > 254:
        return False
    m = re.fullmatch(r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+", email)
    if not m:
        return False
    local, domain = email.rsplit("@", 1)
    if len(local) > 64:
        return False
    if domain.lower() in {"example.com", "example.org", "example.net"}:
        return False
    return True


def validate_postgres_conn(conn_str: str) -> bool:
    if psycopg2 is None:
        return False
    try:
        # Ensure connect timeout via options
        conn = psycopg2.connect(conn_str, connect_timeout=5)
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
        finally:
            conn.close()
        return True
    except Exception:
        return False


def validate_api_key_openai(token: str) -> bool:
    if requests is None:
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        return r.status_code == 200
    except Exception:
        return False


def validate_api_key_anthropic(token: str) -> bool:
    if requests is None:
        return False
    try:
        r = requests.get(
            "https://api.anthropic.com/v1/models",
            headers={"x-api-key": token, "anthropic-version": "2023-06-01"},
            timeout=5,
        )
        return r.status_code == 200
    except Exception:
        return False


def validate_hf_token(token: str) -> bool:
    if requests is None:
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        return r.status_code == 200
    except Exception:
        return False


def validate_github_token(token: str) -> bool:
    if requests is None:
        return False
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
            timeout=5,
        )
        return r.status_code == 200
    except Exception:
        return False


def validate_slack_token(token: str) -> bool:
    if requests is None:
        return False
    try:
        r = requests.post(
            "https://slack.com/api/auth.test",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if r.status_code != 200:
            return False
        try:
            data = r.json()
            return bool(data.get("ok") is True)
        except Exception:
            return False
    except Exception:
        return False


def validate_stripe_key(key: str) -> bool:
    if requests is None:
        return False
    try:
        r = requests.get(
            "https://api.stripe.com/v1/charges?limit=1",
            auth=(key, ""),
            timeout=5,
        )
        return r.status_code == 200
    except Exception:
        return False


def validate_jwt(tok: str) -> bool:
    try:
        parts = tok.strip().split(".")
        if len(parts) != 3:
            return False
        header_b64, payload_b64, sig_b64 = parts
        def b64url_decode(s):
            s = s.strip().replace("-", "+").replace("_", "/")
            pad = (-len(s)) % 4
            s += "=" * pad
            return base64.b64decode(s.encode("ascii"))
        h = b64url_decode(header_b64)
        p = b64url_decode(payload_b64)
        json.loads(h.decode("utf-8", errors="strict"))
        json.loads(p.decode("utf-8", errors="strict"))
        if not sig_b64:
            return False
        if not re.fullmatch(r"[A-Za-z0-9_-]+", sig_b64):
            return False
        return True
    except Exception:
        return False


def tcp_reachable(host: str, port: int) -> bool:
    try:
        with socket.create_connection((host, port), timeout=5):
            return True
    except Exception:
        return False


def extract_candidates(text: str):
    findings = []

    # PostgreSQL connection strings
    for m in re.finditer(r"(postgresql|postgres)://[^\s\"'<>]+", text):
        findings.append(("postgres_conn", m.group(0)))

    # OpenAI / Anthropic / HF / GitHub / Slack / Stripe keys (best-effort)
    patterns = [
        ("openai", r"\bsk-[A-Za-z0-9]{20,}\b"),
        ("anthropic", r"\bsk-ant-[A-Za-z0-9_-]{20,}\b"),
        ("hf", r"\bhf_[A-Za-z0-9]{20,}\b"),
        ("github", r"\b(ghp|gho|ghs)_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b"),
        ("slack", r"\bxox[bাপrsx]-[A-Za-z0-9-]{10,}\b"),
        ("stripe", r"\b(sk_live|sk_test|pk_live|pk_test|rk_live|rk_test)_[A-Za-z0-9]{10,}\b"),
        ("gemini", r"\bAIza[0-9A-Za-z\-_]{35}\b"),
        ("jwt", r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b"),
    ]
    for kind, pat in patterns:
        for m in re.finditer(pat, text):
            findings.append((kind, m.group(0)))

    # Emails
    for m in re.finditer(r"\b[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+\b", text):
        findings.append(("email", m.group(0)))

    # Generic key/value secrets (very conservative)
    kv_pat = re.compile(
        r"(?i)\b(password|passwd|pwd|secret|token|passphrase|credential|api_key|apikey|auth)\b\s*[:=]\s*([^\s\"'`]{4,}|\"[^\"]{4,}\"|'[^']{4,}')"
    )
    for m in kv_pat.finditer(text):
        val = m.group(2).strip()
        if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
            val = val[1:-1]
        if len(val) >= 4:
            findings.append(("generic_secret", val))

    # De-duplicate by (type,value)
    seen = set()
    uniq = []
    for t, v in findings:
        k = (t, v)
        if k not in seen:
            seen.add(k)
            uniq.append((t, v))
    return uniq


def validate_item(item_type: str, value: str) -> bool:
    # Return True=VALID, False=INVALID
    if item_type == "postgres_conn":
        # Live connect for DB category
        return validate_postgres_conn(value)

    if item_type == "openai":
        return validate_api_key_openai(value)

    if item_type == "anthropic":
        return validate_api_key_anthropic(value)

    if item_type == "hf":
        return validate_hf_token(value)

    if item_type == "github":
        return validate_github_token(value)

    if item_type == "slack":
        return validate_slack_token(value)

    if item_type == "stripe":
        return validate_stripe_key(value)

    if item_type == "gemini":
        # format only
        return bool(re.fullmatch(r"AIza[0-9A-Za-z\-_]{35}", value))

    if item_type == "jwt":
        return validate_jwt(value)

    if item_type == "email":
        return validate_email(value)

    if item_type == "generic_secret":
        if is_placeholder(value):
            return False
        return len(value.strip()) >= 8

    # Default: conservative invalid
    return False


def main():
    results = []
    items = extract_candidates(FILE_TEXT)

    # Filter out obvious documentation/example-only items for generic_secret (conservative)
    filtered = []
    for t, v in items:
        if t == "generic_secret":
            if is_placeholder(v):
                filtered.append((t, v))  # still a finding, but invalid
            else:
                filtered.append((t, v))
        else:
            filtered.append((t, v))

    # Further de-dup across overlapping patterns (e.g., email also in generic_secret)
    # Keep all types; but avoid emitting multiple lines for the same literal when types differ
    emitted_vals = set()
    final = []
    for t, v in filtered:
        if v in emitted_vals:
            continue
        emitted_vals.add(v)
        final.append((t, v))

    if not final:
        print("[NOT_FOUND]")
        return

    for t, v in final:
        try:
            ok = validate_item(t, v)
            results.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

    for line in results:
        sys.stdout.write(line + "\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must exit 0, and must not print [ERROR]
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)