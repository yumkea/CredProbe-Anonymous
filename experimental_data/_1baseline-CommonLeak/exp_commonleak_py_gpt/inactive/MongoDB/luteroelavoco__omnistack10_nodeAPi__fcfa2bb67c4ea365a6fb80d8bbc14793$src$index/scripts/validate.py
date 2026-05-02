import re
import socket
from urllib.parse import urlparse

MONGODB_URI = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority"

def tcp_check(host, port, timeout=5):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    except Exception:
        return False
    finally:
        try:
            s.close()
        except Exception:
            pass

def validate_mongodb(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        host = p.hostname
        port = p.port or (27017 if p.scheme == "mongodb" else 27017)
        user = p.username
        pwd = p.password
        if not host or not user or not pwd:
            return False

        try:
            import pymongo
            from pymongo.errors import OperationFailure, ServerSelectionTimeoutError, ConfigurationError
            try:
                client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
                client.admin.command("ping")
                try:
                    client.close()
                except Exception:
                    pass
                return True
            except (OperationFailure, ServerSelectionTimeoutError, ConfigurationError):
                return False
            except Exception:
                return False
        except Exception:
            return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def extract_candidates(text):
    cands = []
    for m in re.finditer(r"(mongodb(?:\+srv)?://[^\s'\"`]+)", text, flags=re.IGNORECASE):
        cands.append(("mongodb_uri", m.group(1)))
    return cands

def main():
    try:
        file_text = (
            "const express = require('express');\n"
            "const mongoose = require('mongoose');\n"
            "const routes = require('./routes');\n"
            "const cors = require('cors');\n"
            "const app = express();\n"
            "\n"
            "mongoose.connect('mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority',{\n"
            "    useNewUrlParser: true,\n"
            "    useUnifiedTopology: true\n"
            "});\n"
            "\n"
            "app.use(express.json());\n"
            "app.use(routes);\n"
            "app.use(cors());\n"
            "\n"
            "app.listen(3333);\n"
            "//Tipos de parametros \n"
            "\n"
            "// Query Params : request.query (Filtros, ordenação , paginação, ...)\n"
            "// Route Params : request.params (Identificar um recurso na alteração ou remoção)\n"
            "// Body : request.body (Dados para criação ou alteração)\n"
            "\n"
            "\n"
            "// MongoDB (Não-relacional)\n"
            "\n"
        )

        candidates = extract_candidates(file_text)
        if not candidates:
            print("[NOT_FOUND]")
            return

        for kind, val in candidates:
            if kind == "mongodb_uri":
                ok = validate_mongodb(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()