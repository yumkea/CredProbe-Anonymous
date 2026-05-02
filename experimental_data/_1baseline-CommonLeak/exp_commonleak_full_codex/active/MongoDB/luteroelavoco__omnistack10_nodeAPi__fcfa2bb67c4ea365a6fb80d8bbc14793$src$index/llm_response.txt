import re
from urllib.parse import urlparse
import pymongo

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        if p.scheme == "mongodb":
            if p.port is None:
                return False
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
        return True
    except Exception:
        return False

def main():
    results = []
    text = """const express = require('express');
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
    mongodb_uris = re.findall(r"mongodb(?:\+srv)?://[^\s'\"`,]+", text)
    if mongodb_uris:
        for uri in mongodb_uris:
            results.append("[VALID]" if validate_mongodb_uri(uri) else "[INVALID]")
    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")