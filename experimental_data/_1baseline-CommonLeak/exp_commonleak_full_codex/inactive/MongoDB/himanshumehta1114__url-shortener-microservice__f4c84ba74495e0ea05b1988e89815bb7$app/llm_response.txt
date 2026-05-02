import re
from urllib.parse import urlparse
import socket

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        host = p.hostname
        port = p.port if p.port else (27017 if p.scheme == "mongodb" else 27017)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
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
    except Exception:
        return False

def main():
    results = []
    try:
        content = """const express = require('express');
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
        mongo_uris = re.findall(r'mongodb(?:\+srv)?://[^\s\'"]+', content)
        for uri in mongo_uris:
            ok = validate_mongodb_uri(uri)
            results.append("[VALID]" if ok else "[INVALID]")
        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")