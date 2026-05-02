import re
import sys
import base64
import json
import socket
from urllib.parse import urlparse

CONTENT = r"""
<h1 align="center" id="heading"> Select a Proxmox Helper </h1>

<p align="center"><sub> Always remember to use due diligence when sourcing scripts and automation tasks from third-party sites. </sub></p>

<a href="https://github.com/tteck/Proxmox/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue" ></a> <a href="https://github.com/tteck/Proxmox/discussions"><img src="https://img.shields.io/badge/%F0%9F%92%AC-Discussions-orange" /></a> <a href="https://github.com/tteck/Proxmox/blob/main/CHANGELOG.MD"><img src="https://img.shields.io/badge/🔶-Changelog-blue" /></a> <a
href="https://ko-fi.com/D1D7EP4GF"><img src="https://img.shields.io/badge/%E2%98%95-Buy%20me%20a%20coffee-red" /></a>

...
  db_url: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb/homeassistant?client_encoding=utf8
...
 admin@yacht.local
...
 admin@example.com
...
"""

PLACEHOLDER_PAT = re.compile(
    r"^(?:x{3,}|your[_-]?(?:api)?[_-]?key[_-]?here|changeme|todo|example|test|pass|pwd|password|<\s*password\s*>|<\s*placeholder\s*>|enter)$",
    re.IGNORECASE,
)

def is_placeholder(v: str) -> bool:
    v2 = v.strip().strip('"').strip("'")
    return bool(PLACEHOLDER_PAT.match(v2))

def safe_print(label: str):
    sys.stdout.write(label + "\n")

def validate_email(email: str) -> bool:
    email = email.strip()
    if len(email) > 254:
        return False
    if not re.fullmatch(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,63}", email):
        return False
    local, domain = email.rsplit("@", 1)
    if local.startswith(".") or local.endswith(".") or ".." in local:
        return False
    if domain.startswith("-") or domain.endswith("-") or ".." in domain:
        return False
    return True

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        if not host or port <= 0 or port > 65535:
            return False
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_uri(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.username or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if not (p.port or 5432):
            return False
        return True
    except Exception:
        return False

def validate_postgres_live(uri: str) -> bool:
    # Live connect per spec; if lib missing or connection/auth fails -> INVALID
    try:
        import psycopg2  # type: ignore
        conn = psycopg2.connect(uri, connect_timeout=5)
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

def extract_candidates(text: str):
    findings = []

    # DB connection strings
    for m in re.finditer(r"\bpostgresql://[^\s'\"<>]+", text, flags=re.IGNORECASE):
        findings.append(("postgres_uri", m.group(0)))

    # Emails (avoid false positives by using strict)
    for m in re.finditer(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,63}\b", text):
        findings.append(("email", m.group(0)))

    # Generic secrets shown as "password" blocks in docs: capture nearby code block values
    # Here, only explicit non-placeholder values should count; in this file, examples are placeholders.
    pw_blocks = re.findall(r"\bpassword\b\s*[\r\n]+\s*```(?:yaml)?\s*([\s\S]*?)```", text, flags=re.IGNORECASE)
    for blk in pw_blocks:
        val = blk.strip()
        if val:
            findings.append(("generic_password", val))

    return findings

def validate(kind: str, value: str) -> bool:
    if kind == "email":
        return validate_email(value)
    if kind == "postgres_uri":
        if not validate_postgres_uri(value):
            return False
        # Attempt live connect; if host unreachable, still INVALID per spec.
        return validate_postgres_live(value)
    if kind == "generic_password":
        v = value.strip().strip('"').strip("'")
        if not v:
            return False
        if is_placeholder(v):
            return False
        if len(v) < 8:
            return False
        return True
    return False

def main():
    try:
        candidates = extract_candidates(CONTENT)

        # Deduplicate exact (kind,value)
        seen = set()
        uniq = []
        for k, v in candidates:
            key = (k, v)
            if key not in seen:
                seen.add(key)
                uniq.append((k, v))

        # Prefer under-reporting: filter out obvious documentation placeholders and ultra-common examples
        filtered = []
        for k, v in uniq:
            if k == "generic_password":
                vv = v.strip().strip('"').strip("'")
                if is_placeholder(vv):
                    continue
            filtered.append((k, v))

        if not filtered:
            safe_print("[NOT_FOUND]")
            return

        for k, v in filtered:
            ok = False
            try:
                ok = validate(k, v)
            except Exception:
                ok = False
            safe_print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; print INVALID (pipeline will not mark as ERROR)
        safe_print("[INVALID]")

if __name__ == "__main__":
    main()