import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse, unquote

def safe_print(label):
    sys.stdout.write(label + "\n")

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtoken", "your_token", "todo", "tbd", "xxx", "example", "test",
        "<placeholder>", "placeholder", "dummy", "sample", "replace_me", "replace-me"
    ]
    if v in placeholders:
        return True
    if "your " in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_postgres_connstr(conn: str, timeout=5) -> bool:
    try:
        import psycopg2
        import psycopg2.extras  # noqa: F401
    except Exception:
        return False

    try:
        u = urlparse(conn)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        user = unquote(u.username or "")
        password = unquote(u.password or "")
        dbname = (u.path or "").lstrip("/")
        if not host or not user or not dbname:
            return False

        # Prefer SSL if requested by DSN, otherwise try without explicit SSLmode.
        sslmode = "require"
        conn_kwargs = dict(
            host=host,
            port=port,
            user=user,
            password=password,
            dbname=dbname,
            connect_timeout=int(timeout),
            sslmode=sslmode,
        )
        try:
            con = psycopg2.connect(**conn_kwargs)
        except Exception:
            # If require fails, try without forcing sslmode (some servers terminate)
            conn_kwargs.pop("sslmode", None)
            con = psycopg2.connect(**conn_kwargs)

        try:
            con.autocommit = True
            cur = con.cursor()
            cur.execute("SELECT 1;")
            row = cur.fetchone()
            cur.close()
            con.close()
            return row is not None and row[0] == 1
        except Exception:
            try:
                con.close()
            except Exception:
                pass
            return False
    except Exception:
        return False

def _b64url_decode(seg: str) -> bytes:
    seg = seg.strip()
    pad = "=" * ((4 - (len(seg) % 4)) % 4)
    return base64.urlsafe_b64decode(seg + pad)

def validate_jwt(jwt: str) -> bool:
    try:
        parts = jwt.strip().split(".")
        if len(parts) != 3:
            return False
        header_b = _b64url_decode(parts[0])
        payload_b = _b64url_decode(parts[1])
        sig_b = _b64url_decode(parts[2])
        if len(sig_b) < 8:
            return False
        header = json.loads(header_b.decode("utf-8", "strict"))
        payload = json.loads(payload_b.decode("utf-8", "strict"))
        if not isinstance(header, dict) or not isinstance(payload, dict):
            return False
        if "alg" not in header or "typ" not in header:
            return False
        return True
    except Exception:
        return False

def main():
    found = []

    file_text = """#!/usr/bin/env node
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

    # PostgreSQL connection string detection
    pg_matches = re.findall(r'postgresql://[^\s"\']+', file_text)
    for m in pg_matches:
        found.append(("postgres_conn", m))

    # JWT detection (commented but present)
    jwt_matches = re.findall(r'\beyJ[a-zA-Z0-9_-]+\.[a-zA-Z0-9_-]+\.[a-zA-Z0-9_-]+\b', file_text)
    for j in jwt_matches:
        found.append(("jwt", j))

    if not found:
        safe_print("[NOT_FOUND]")
        return

    for kind, val in found:
        try:
            if kind == "postgres_conn":
                ok = validate_postgres_connstr(val, timeout=5)
                safe_print("[VALID]" if ok else "[INVALID]")
            elif kind == "jwt":
                ok = validate_jwt(val)
                safe_print("[VALID]" if ok else "[INVALID]")
            else:
                # Fallback generic secret validation (not expected here)
                if is_placeholder(val) or len(val.strip()) < 8:
                    safe_print("[INVALID]")
                else:
                    safe_print("[VALID]")
        except Exception:
            safe_print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Ensure exit code 0 and no [ERROR] output
        safe_print("[INVALID]")
        sys.exit(0)
    sys.exit(0)