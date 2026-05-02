import re
import socket
from urllib.parse import urlparse, unquote

def safe_print(label):
    if label not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        label = "[INVALID]"
    print(label)

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port or (27017 if p.scheme == "mongodb" else 27017)
        user = unquote(p.username) if p.username else ""
        pwd = unquote(p.password) if p.password else ""
        if not user or not pwd:
            return False

        # Live validation: TCP reachability to host:port
        return tcp_check(p.hostname, port, timeout=5)
    except Exception:
        return False

def main():
    findings = []

    content = r"""const express = require('express');
const mongoose = require('mongoose');
const routes = require('./routes');
const cors = require('cors');
const app = express();

mongoose.connect('mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority',{
    useNewUrlParser: true,
    useUnifiedTopology: true
});

app.use(express.json());
app.use(routes);
app.use(cors());

app.listen(3333);
//Tipos de parametros 

// Query Params : request.query (Filtros, ordenação , paginação, ...)
// Route Params : request.params (Identificar um recurso na alteração ou remoção)
// Body : request.body (Dados para criação ou alteração)


// MongoDB (Não-relacional)
"""

    # MongoDB URI detection (quoted)
    mongo_uris = re.findall(r"""['"]((?:mongodb\+srv|mongodb)://[^'"]+)['"]""", content)
    for uri in mongo_uris:
        findings.append(("mongodb_uri", uri))

    if not findings:
        safe_print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "mongodb_uri":
                safe_print("[VALID]" if validate_mongodb_uri(value) else "[INVALID]")
            else:
                safe_print("[INVALID]")
        except Exception:
            safe_print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid finding if something unexpected occurs
        safe_print("[INVALID]")