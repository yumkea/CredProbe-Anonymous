import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc(jdbc_url):
    try:
        m = re.match(r"^jdbc:mysql://([^/?#]+)(/[^?]*)?\?(.*)$", jdbc_url.strip())
        if not m:
            return False
        hostport = m.group(1)
        query = m.group(3)
        if ":" in hostport:
            host, port_s = hostport.rsplit(":", 1)
            port = int(port_s)
        else:
            host, port = hostport, 3306

        qs = parse_qs(query, keep_blank_values=True)
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]

        if not host or not user or not password:
            return False

        s = socket.create_connection((host, port), timeout=5)
        try:
            s.settimeout(5)
            data = s.recv(4)
            return isinstance(data, (bytes, bytearray)) and len(data) > 0
        finally:
            s.close()
    except Exception:
        return False

def main():
    findings = []

    text = """Project Handover Note
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: MySQL JDBC URL
Status Label: active
Exact Credential: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""

    jdbc_matches = re.findall(r'jdbc:mysql://[^\s"\']+', text)
    for jdbc in jdbc_matches:
        findings.append(("mysql_jdbc", jdbc))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ftype, value in findings:
        try:
            if ftype == "mysql_jdbc":
                ok = validate_mysql_jdbc(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")