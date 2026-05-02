import re, sys, socket, base64, json
from urllib.parse import urlparse

def safe_print(label):
    sys.stdout.write(label + "\n")

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example",
        "test", "sample", "dummy", "password", "pass", "secret", "token"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x+", v):
        return True
    if "your_" in v or "your-" in v:
        return True
    return False

def validate_postgres_conn(conn: str) -> bool:
    try:
        import psycopg2
    except Exception:
        return False
    try:
        dsn = conn.strip()
        if not (dsn.startswith("postgresql://") or dsn.startswith("postgres://")):
            return False
        parsed = urlparse(dsn)
        if parsed.scheme not in ("postgresql", "postgres"):
            return False
        user = parsed.username
        pwd = parsed.password
        host = parsed.hostname
        port = parsed.port or 5432
        dbname = (parsed.path or "").lstrip("/") or None
        if not (user and pwd and host and dbname):
            return False

        # Connect with short timeout and read-only query
        c = psycopg2.connect(
            dbname=dbname,
            user=user,
            password=pwd,
            host=host,
            port=port,
            connect_timeout=5,
            sslmode="require",
        )
        try:
            c.set_session(readonly=True, autocommit=True)
            cur = c.cursor()
            cur.execute("SELECT 1;")
            row = cur.fetchone()
            cur.close()
            return row is not None and row[0] == 1
        finally:
            c.close()
    except Exception:
        return False

def b64url_decode(seg: str) -> bytes:
    s = seg.strip()
    s += "=" * ((4 - (len(s) % 4)) % 4)
    return base64.urlsafe_b64decode(s.encode("utf-8"))

def validate_jwt(token: str) -> bool:
    try:
        parts = token.strip().split(".")
        if len(parts) != 3:
            return False
        header_b = b64url_decode(parts[0])
        payload_b = b64url_decode(parts[1])
        header = json.loads(header_b.decode("utf-8"))
        payload = json.loads(payload_b.decode("utf-8"))
        if not isinstance(header, dict) or not isinstance(payload, dict):
            return False
        if "alg" not in header or "typ" not in header:
            return False
        # signature existence only (no verification)
        if not parts[2] or len(parts[2]) < 8:
            return False
        return True
    except Exception:
        return False

def detect_items(text: str):
    found = []

    # PostgreSQL connection string
    for m in re.finditer(r"\bpostgres(?:ql)?://[^\s\"'`]+", text):
        val = m.group(0)
        # Avoid trailing punctuation
        val = val.rstrip(");,]")
        found.append(("postgres_conn", val))

    # JWT-like token (eyJ...)
    for m in re.finditer(r"\beyJ[A-Za-z0-9_\-]+=*\.[A-Za-z0-9_\-]+=*\.[A-Za-z0-9_\-]+=*\b", text):
        found.append(("jwt", m.group(0)))

    # Generic secrets: password-like string literals assigned (conservative)
    for m in re.finditer(r"\b(pass(?:word)?|passwd|pwd|secret|token|api[_-]?key|apikey|auth)\b\s*[:=]\s*['\"]([^'\"]+)['\"]", text, re.IGNORECASE):
        keyname = m.group(1)
        val = m.group(2)
        if val and len(val.strip()) >= 3:
            found.append(("generic_secret", val))

    # PII: email (none expected, but included)
    for m in re.finditer(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b", text):
        found.append(("email", m.group(0)))

    # De-dup by (type,value)
    uniq = []
    seen = set()
    for t, v in found:
        k = (t, v)
        if k not in seen:
            seen.add(k)
            uniq.append((t, v))
    return uniq

def validate_item(item_type: str, value: str) -> str:
    try:
        if item_type == "postgres_conn":
            return "[VALID]" if validate_postgres_conn(value) else "[INVALID]"
        if item_type == "jwt":
            return "[VALID]" if validate_jwt(value) else "[INVALID]"
        if item_type == "email":
            # basic format already matched
            return "[VALID]"
        if item_type == "generic_secret":
            v = value.strip()
            if len(v) < 8 or is_placeholder(v):
                return "[INVALID]"
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    text = """#!/usr/bin/env node
const Sequelize = require('sequelize');
const Usuario = require('./resources/models/usuario');
//Bcrypt - para segurança :D
//const bcrypt = require('bcrypt');
//const senha = 'abc123';

class DatabaseSQL {
    constructor() {
        this.ImersaoNudesJS = {};
        this.UserModel = {};
    }
    async conectar() {
        const herokuPostgres = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb";
        this.ImersaoNudesJS = new Sequelize(
            herokuPostgres,
            {
                dialect: 'postgres',
                dialectOptions: {
                    ssl: true,
                    requestTimeout: 30000, // timeout = 30 seconds
                },
            },
        );
        await this.definirModelo();
    }
    async definirModelo() {
        this.UserModel = this.ImersaoNudesJS.define('Users', {
            ID: {
                type: Sequelize.INTEGER,
                primaryKey: true,
                autoIncrement: true
            },
            USERNAME: Sequelize.STRING,
            PASSWORD: Sequelize.STRING,
        });

      
        await this.UserModel.sync({ force: true })

        await this.UserModel.create({
            USERNAME: 'Rodrigo',
            PASSWORD: '123'
        });
       

        /*await this.UserModel.create({
            USERNAME: 'Rodrigo',
            PASSWORD: '123'
        });

        await this.EmployeeModel.create({
            NOME: 'Rodrigo',
            IDADE: '19',
            DATA_NASCIMENTO: '1998-03-11',
            fk_userId: '1',
        });*/




        //eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VybmFtZSI6IlJvZHJpZ28iLCJpZFRva2VuIjoiQUFCQkNDIiwiaWF0IjoxNTE3NTc3ODI5fQ.i2RjyH_OwaXKnvGN9Y1NNujHt2gRs4RQtVYPovmLYIo
    }
}
module.exports = DatabaseSQL;
"""
    items = detect_items(text)

    # Filter out obvious non-secrets from generic_secret: e.g., short numeric "123"
    filtered = []
    for t, v in items:
        if t == "generic_secret":
            if len(v.strip()) < 8:
                continue
        filtered.append((t, v))
    items = filtered

    if not items:
        safe_print("[NOT_FOUND]")
        return

    for t, v in items:
        safe_print(validate_item(t, v))

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; emit INVALID as per requirement
        safe_print("[INVALID]")