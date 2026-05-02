import re
import socket
from urllib.parse import urlparse

try:
    import pymongo
except Exception:
    pymongo = None


FILE_TEXT = r"""const express = require('express');
var mongoose = require('mongoose');
const port = process.env.PORT || 3000;
const app = express();

mongoose.Promise = global.Promise;

mongoose.connect('mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin');

var urlDir = mongoose.model('urlDirectory', {
    url : {
      type : String,
      required : true,
      minlength : 1
    },
    shortLink : {
      type : Number,
      default : null
    }
});

app.use(express.static(__dirname + '/public'));

app.get('/new/:url', (req,res) => {
    var shortID = Math.floor(Math.random() * 10000);
    console.log(shortID);

    var shortUrl = new urlDir({
      url : req.params.url,
      shortLink : shortID
    });

    shortUrl.save().then((doc) => {
      res.send(doc);
    }, (e) => {
      console.log(`Unable to save to db`);
    })
});

app.get('/:urlID',(req,res) => {
    urlDir.findOne({shortLink : req.params.urlID}).then((doc) => {
      if(!doc){
        return res.status(400).send();
      }else{
        res.redirect('https://' + doc.url);
      }
    }).catch((e) => {
      res.status(400).send();
    });
});

app.listen(port, () => {
  console.log(`Server is up on port : ${port}`);
});
"""


def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def validate_mongodb_uri(uri):
    try:
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False

        host = u.hostname
        port = u.port or (27017 if u.scheme == "mongodb" else 27017)
        if not host:
            return False

        if not tcp_check(host, port, timeout=5.0):
            return False

        if pymongo is None:
            return False

        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        try:
            client.close()
        except Exception:
            pass
        return True
    except Exception:
        return False


def main():
    results = []
    try:
        # MongoDB connection string
        m = re.search(r"(mongodb(?:\+srv)?://[^\s'\"`]+)", FILE_TEXT)
        if m:
            uri = m.group(1)
            ok = validate_mongodb_uri(uri)
            results.append("[VALID]" if ok else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
            return

        for r in results:
            print(r)
    except Exception:
        # Must not crash; if detection happened, mark it invalid; else not found
        if results:
            for _ in results:
                print("[INVALID]")
        else:
            print("[NOT_FOUND]")


if __name__ == "__main__":
    main()