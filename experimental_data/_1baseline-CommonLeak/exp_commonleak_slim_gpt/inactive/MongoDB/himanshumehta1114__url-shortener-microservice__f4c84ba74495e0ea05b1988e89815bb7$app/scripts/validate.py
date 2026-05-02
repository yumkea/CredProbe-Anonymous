import re
import sys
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
        host = u.hostname
        port = u.port or (27017 if u.scheme == "mongodb" else 27017)
        if not host:
            return False
        return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def is_placeholder(s):
    if s is None:
        return True
    v = s.strip().lower()
    if not v:
        return True
    placeholders = {
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
        "tbd", "xxx", "xxxx", "example", "test", "<placeholder>", "placeholder",
        "password", "pass", "secret", "token", "apikey", "api_key"
    }
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def main():
    try:
        content = r"""const express = require('express');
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
        findings = []

        # MongoDB connection string(s)
        mongo_uris = re.findall(r"(mongodb(?:\+srv)?://[^\s'\"\\)]+)", content)
        for uri in mongo_uris:
            findings.append(("mongodb_uri", uri))

        # Generic secret patterns in MongoDB URI (username/password)
        for _, uri in findings:
            try:
                u = urlparse(uri)
                if u.username is not None:
                    user = unquote(u.username)
                    if user and not is_placeholder(user):
                        findings.append(("generic_secret_username", user))
                    else:
                        findings.append(("generic_secret_username", user))
                if u.password is not None:
                    pwd = unquote(u.password)
                    findings.append(("generic_secret_password", pwd))
            except Exception:
                pass

        printed_any = False
        # De-duplicate exact (type,value) pairs while preserving order
        seen = set()
        uniq = []
        for t, v in findings:
            key = (t, v)
            if key not in seen:
                seen.add(key)
                uniq.append((t, v))

        for t, v in uniq:
            printed_any = True
            try:
                if t == "mongodb_uri":
                    ok = validate_mongodb_uri(v)
                    sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
                elif t in ("generic_secret_username", "generic_secret_password"):
                    if v is None:
                        sys.stdout.write("[INVALID]\n")
                    else:
                        val = str(v).strip()
                        if len(val) >= 3 and not is_placeholder(val):
                            sys.stdout.write("[VALID]\n")
                        else:
                            sys.stdout.write("[INVALID]\n")
                else:
                    sys.stdout.write("[INVALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")

        if not printed_any:
            sys.stdout.write("[NOT_FOUND]\n")
    except Exception:
        # Must not crash; if something goes wrong, treat as invalid signal rather than raising.
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()