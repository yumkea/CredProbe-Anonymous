import re
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5):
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
        if not u.hostname:
            return False
        port = u.port or (27017 if u.scheme == "mongodb" else 27017)
        if not (1 <= int(port) <= 65535):
            return False
        # "Live" check: TCP reachability to MongoDB port
        return tcp_check(u.hostname, int(port), timeout=5)
    except Exception:
        return False

def main():
    findings = []

    content = r"""const express = require('express');
var mongoose = require('mongoose');
const port = process.env.PORT || 3000;
const app = express();

mongoose.Promise = global.Promise;

mongoose.connect('mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin');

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

    # MongoDB connection string detection (prefer under-reporting; only explicit mongodb://)
    for m in re.finditer(r"(mongodb(?:\+srv)?://[^\s'\"<>]+)", content):
        uri = m.group(1).strip().rstrip(");,")
        findings.append(("mongodb_uri", uri))

    if not findings:
        print("[NOT_FOUND]")
        return

    for typ, val in findings:
        try:
            if typ == "mongodb_uri":
                ok = validate_mongodb_uri(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID instead.
        print("[INVALID]")