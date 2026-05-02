import re
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_url(conn_str):
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.port or not u.path or u.path == "/":
            return False
        user = unquote(u.username or "")
        pwd = unquote(u.password or "")
        if not user or not pwd:
            return False

        try:
            import psycopg2
            conn = psycopg2.connect(
                host=u.hostname,
                port=u.port,
                user=user,
                password=pwd,
                dbname=(u.path or "/")[1:],
                connect_timeout=5,
                sslmode="prefer",
            )
            try:
                cur = conn.cursor()
                cur.execute("SELECT 1")
                cur.fetchone()
                cur.close()
                conn.close()
                return True
            except Exception:
                try:
                    conn.close()
                except Exception:
                    pass
                return False
        except Exception:
            # If driver not available or auth fails or network fails, fall back to reachability:
            # but label should reflect "actually verified" best-effort; reachability alone isn't auth.
            return False
    except Exception:
        return False

def extract_candidates(text):
    cands = []

    # Postgres connection string
    for m in re.finditer(r'\bpostgres(?:ql)?://[^\s\'"]+', text, re.IGNORECASE):
        cands.append(("postgres_url", m.group(0)))

    # Basic URL-embedded credentials user:pass@host (avoid common false positives)
    for m in re.finditer(r'\b[a-zA-Z][a-zA-Z0-9._-]{0,63}:[^@\s]{3,128}@[a-zA-Z0-9.-]+\b', text):
        cands.append(("basic_url_creds", m.group(0)))

    # Generic secret env var patterns (key: value) - very conservative
    for m in re.finditer(r'(?im)^\s*-\s*name:\s*([A-Z0-9_]*?(?:PASSWORD|PASSWD|PWD|SECRET|TOKEN|KEY|CREDENTIAL|API_KEY|APIKEY|AUTH)[A-Z0-9_]*)\s*\n\s*value:\s*([^\n#]+)\s*$', text):
        k = m.group(1)
        v = m.group(2).strip().strip('"').strip("'")
        cands.append(("generic_kv", (k, v)))

    # Emails
    for m in re.finditer(r'\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b', text, re.IGNORECASE):
        cands.append(("email", m.group(0)))

    # JWT
    for m in re.finditer(r'\beyJ[a-zA-Z0-9_-]+\.[a-zA-Z0-9_-]+\.[a-zA-Z0-9_-]+\b', text):
        cands.append(("jwt", m.group(0)))

    # SSH public keys
    for m in re.finditer(r'\b(ssh-rsa|ssh-ed25519|ecdsa-sha2-[^\s]+)\s+([A-Za-z0-9+/=]{20,})', text):
        cands.append(("ssh_pub", m.group(0)))

    return cands

def is_placeholder(val):
    v = (val or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourpassword", "your_password", "password", "pass", "secret", "token",
        "apikey", "api_key", "example", "test", "todo", "<placeholder>", "xxx", "xxxx"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["<", ">", "replace", "placeholder"]):
        return True
    return False

def validate_generic_secret(k, v):
    try:
        if is_placeholder(v):
            return False
        if len(v.strip()) < 8:
            return False
        # Avoid treating obvious non-secrets as valid
        if re.fullmatch(r'(true|false|null|none|\d+)', v.strip(), re.IGNORECASE):
            return False
        return True
    except Exception:
        return False

def main():
    text = """apiVersion: apps/v1
kind: Deployment
metadata:
  name: jhipsterpress
  namespace: default
spec:
  replicas: 1
  selector:
    matchLabels:
      app: jhipsterpress
      version: "v1"
  template:
    metadata:
      labels:
        app: jhipsterpress
        version: "v1"
    spec:
      initContainers:
        - name: init-ds
          image: busybox
          command:
            - '/bin/sh'
            - '-c'
            - |
                while true
                do
                  rt=$(nc -z -w 1 jhipsterpress-postgresql 5432)
                  if [ $? -eq 0 ]; then
                    echo "DB is UP"
                    break
                  fi
                  echo "DB is not yet reachable;sleep for 10s before retry"
                  sleep 10
                done
      containers:
      - name: jhipsterpress-app
        image: galore/jhipsterpress
        env:
        - name: SPRING_PROFILES_ACTIVE
          value: prod
        - name: SPRING_DATASOURCE_URL
          value: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
        - name: SPRING_DATA_JEST_URI
          value: http://jhipsterpress-elasticsearch.default.svc.cluster.local:9200
        - name: JAVA_OPTS
          value: " -Xmx256m -Xms256m"
        resources:
          requests:
            memory: "256Mi"
            cpu: "500m"
          limits:
            memory: "512Mi"
            cpu: "1"
        ports:
        - name: http
          containerPort: 8080
        readinessProbe:
          httpGet:
            path: /management/health
            port: http
          initialDelaySeconds: 20
          periodSeconds: 15
          failureThreshold: 6
        livenessProbe:
          httpGet:
            path: /management/health
            port: http
          initialDelaySeconds: 120
"""

    candidates = extract_candidates(text)

    # Deduplicate by value while preserving order
    seen = set()
    uniq = []
    for typ, val in candidates:
        key = (typ, str(val))
        if key in seen:
            continue
        seen.add(key)
        uniq.append((typ, val))

    if not uniq:
        print("[NOT_FOUND]")
        return

    for typ, val in uniq:
        try:
            if typ == "postgres_url":
                ok = validate_postgres_url(val)
                print("[VALID]" if ok else "[INVALID]")
            elif typ == "basic_url_creds":
                # Format check only
                m = re.match(r'^([a-zA-Z][a-zA-Z0-9._-]{0,63}):([^@\s]{3,128})@([a-zA-Z0-9.-]+)$', val)
                if not m:
                    print("[INVALID]")
                else:
                    user, pwd, host = m.group(1), m.group(2), m.group(3)
                    if is_placeholder(user) or is_placeholder(pwd):
                        print("[INVALID]")
                    else:
                        print("[VALID]")
            elif typ == "generic_kv":
                k, v = val
                ok = validate_generic_secret(k, v)
                print("[VALID]" if ok else "[INVALID]")
            elif typ == "email":
                # Simple email format check
                ok = bool(re.fullmatch(r'[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}', val, re.IGNORECASE))
                print("[VALID]" if ok else "[INVALID]")
            elif typ == "jwt":
                # JWT structure + base64url decode header/payload to JSON-like objects
                import base64, json
                parts = val.split(".")
                if len(parts) != 3:
                    print("[INVALID]")
                    continue
                def b64u_decode(s):
                    s += "=" * ((4 - len(s) % 4) % 4)
                    return base64.urlsafe_b64decode(s.encode("utf-8"))
                try:
                    hdr = json.loads(b64u_decode(parts[0]).decode("utf-8", "strict"))
                    pld = json.loads(b64u_decode(parts[1]).decode("utf-8", "strict"))
                    ok = isinstance(hdr, dict) and isinstance(pld, dict)
                except Exception:
                    ok = False
                print("[VALID]" if ok else "[INVALID]")
            elif typ == "ssh_pub":
                # Base64 part decodable
                import base64
                m = re.match(r'^(ssh-rsa|ssh-ed25519|ecdsa-sha2-[^\s]+)\s+([A-Za-z0-9+/=]{20,})', val)
                if not m:
                    print("[INVALID]")
                else:
                    b64 = m.group(2)
                    try:
                        base64.b64decode(b64.encode("ascii"), validate=True)
                        print("[VALID]")
                    except Exception:
                        print("[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()