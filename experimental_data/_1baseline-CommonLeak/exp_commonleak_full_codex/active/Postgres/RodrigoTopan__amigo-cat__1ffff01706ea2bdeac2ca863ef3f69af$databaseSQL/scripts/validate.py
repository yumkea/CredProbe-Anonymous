import re
import json
import base64
from urllib.parse import urlparse
import psycopg2

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "your_api_key_here", "placeholder", "sample", "dummy", "null", "none"
    }
    return v in placeholders or v.startswith("your_") or v.startswith("example_")

def validate_postgres(conn_str: str) -> str:
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not p.username or not p.password or not p.hostname or not p.path:
            return "[INVALID]"
        conn = psycopg2.connect(conn_str, connect_timeout=5)
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1;")
            _ = cur.fetchone()
            cur.close()
            conn.close()
            return "[VALID]"
        except Exception:
            try:
                conn.close()
            except Exception:
                pass
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_jwt(token: str) -> str:
    try:
        parts = token.split(".")
        if len(parts) != 3:
            return "[INVALID]"
        def b64url_decode(seg: str):
            seg += "=" * ((4 - len(seg) % 4) % 4)
            return base64.urlsafe_b64decode(seg.encode())
        h = b64url_decode(parts[0]).decode("utf-8")
        p = b64url_decode(parts[1]).decode("utf-8")
        json.loads(h)
        json.loads(p)
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def validate_generic_secret(value: str) -> str:
    try:
        if not value or not value.strip():
            return "[INVALID]"
        if is_placeholder(value):
            return "[INVALID]"
        return "[VALID]" if len(value.strip()) >= 8 else "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    results = []
    try:
        content = """#!/usr/bin/env node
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
module.exports = DatabaseSQL;"""

        pg_matches = re.findall(r'postgres(?:ql)?://[^\s"\'`]+', content)
        for m in pg_matches:
            results.append(validate_postgres(m))

        jwt_matches = re.findall(r'\beyJ[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+\b', content)
        for t in jwt_matches:
            results.append(validate_jwt(t))

        weak_pw_matches = re.findall(r'PASSWORD\s*:\s*[\'"]([^\'"]+)[\'"]', content)
        for pw in weak_pw_matches:
            results.append(validate_generic_secret(pw))

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                if r not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                    print("[INVALID]")
                else:
                    print(r)
    except Exception:
        print("[INVALID]")