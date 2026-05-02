import re
import base64
import json
from urllib.parse import urlparse
import psycopg2

def is_placeholder(v):
    if v is None:
        return True
    s = str(v).strip().lower()
    placeholders = {
        "xxx", "changeme", "todo", "example", "test", "your_key_here",
        "<placeholder>", "placeholder", "your_api_key_here", "none", "null"
    }
    return s in placeholders or s == ""

def validate_postgres_conn(uri):
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("postgres", "postgresql"):
            return False
        conn = psycopg2.connect(uri, connect_timeout=5)
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1;")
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
        return False

def validate_jwt(token):
    try:
        parts = token.split(".")
        if len(parts) != 3:
            return False
        for p in parts[:2]:
            pad = "=" * (-len(p) % 4)
            data = base64.urlsafe_b64decode((p + pad).encode("utf-8"))
            json.loads(data.decode("utf-8"))
        return True
    except Exception:
        return False

def validate_generic_secret(value):
    if is_placeholder(value):
        return False
    return len(str(value)) >= 8

if __name__ == "__main__":
    findings = []

    text = r'''#!/usr/bin/env node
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
        const herokuPostgres = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb";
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
module.exports = DatabaseSQL;'''

    pg_matches = re.findall(r'postgres(?:ql)?://[^\s"\']+', text, flags=re.IGNORECASE)
    for m in pg_matches:
        findings.append(("postgres", m))

    jwt_matches = re.findall(r'\beyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\b', text)
    for m in jwt_matches:
        findings.append(("jwt", m))

    # Generic secret-style assignment detection
    generic_matches = re.findall(r'(?i)\b(password|passwd|pwd|secret|token|key|passphrase|credential|api_key|apikey|auth)\b\s*[:=]\s*[\'"]([^\'"]+)[\'"]', text)
    for _, val in generic_matches:
        findings.append(("generic", val))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for t, v in findings:
            try:
                if t == "postgres":
                    print("[VALID]" if validate_postgres_conn(v) else "[INVALID]")
                elif t == "jwt":
                    print("[VALID]" if validate_jwt(v) else "[INVALID]")
                elif t == "generic":
                    print("[VALID]" if validate_generic_secret(v) else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")