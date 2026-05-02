import re
import socket
from urllib.parse import urlparse, unquote

try:
    import pymongo
except Exception:
    pymongo = None


MONGO_URI = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority"


def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def validate_mongodb(uri):
    # Prefer real auth ping; if library unavailable, fallback to TCP reachability
    try:
        u = urlparse(uri)
        host = u.hostname
        port = u.port or 27017
        if not host:
            return False

        if pymongo is None:
            return tcp_check(host, port, timeout=5)

        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        try:
            client.admin.command("ping")
            return True
        finally:
            try:
                client.close()
            except Exception:
                pass
    except Exception:
        return False


def find_mongodb_uris(text):
    # Conservative: only match mongodb:// or mongodb+srv:// with no whitespace or quotes
    uris = re.findall(r"(mongodb(?:\+srv)?://[^\s'\"<>]+)", text)
    # Deduplicate preserving order
    seen = set()
    out = []
    for u in uris:
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out


def main():
    file_text = r"""const express = require('express');
const mongoose = require('mongoose');
const routes = require('./routes');
const cors = require('cors');
const app = express();

mongoose.connect('mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority',{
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

    found = []

    mongo_uris = find_mongodb_uris(file_text)
    for uri in mongo_uris:
        found.append(("mongodb_uri", uri))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        try:
            if kind == "mongodb_uri":
                ok = validate_mongodb(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; treat as invalid result
        try:
            print("[INVALID]")
        except Exception:
            pass