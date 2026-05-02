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
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        host = p.hostname
        port = p.port or (27017 if p.scheme == "mongodb" else 27017)
        if not host:
            return False
        if not tcp_check(host, port, timeout=5):
            return False
        return True
    except Exception:
        return False

def validate_generic_secret_value(val):
    try:
        v = (val or "").strip()
        if len(v) < 8:
            return False
        low = v.lower()
        placeholders = [
            "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
            "yourtokenhere", "your_token_here", "todo", "tbd", "example", "test", "dummy",
            "<placeholder>", "placeholder", "xxxx", "xxx", "password", "passw0rd"
        ]
        if any(ph in low for ph in placeholders):
            return False
        return True
    except Exception:
        return False

def main():
    results = []
    try:
        content = r"""const express = require('express')
const app = express()
const mongoose = require('mongoose')
const Product = require('./modals/ProductModal')
 

// const db = mongoose.connection
// db.on('error',(error)=> console.error(error))
// db.once('open',())
//middleware ( every you click the route the middleware is running)
 app.use(express.json())
 // middleware for update
 app.use(express.urlencoded({extended:false}))
//in here you click the route it check auth

// ROUTES
app.get('/',(req,res)=>{
    res.send('We are on home')
})  

app.get('/blog',(req,res)=>{
    res.send('we are on blog')
})
// get all product 
app.get('/product',async(req,res) =>{
    try {
        const products =await Product.find({});
        res.status(200).json(products)
    } catch (error) {
        res.status(500).json({message:error.message})
    }
})
//get single product
app.get('/product/:id', async(req,res)=>{
    try {
        const {id} = req.params
        const product= await Product.findById(id)
        res.status(200).json(product)
    } catch (error) {
        res.status(500).json({message:error.message})
    }
})
//updata product with id
app.put('/product/:id', async(req,res)=>{
    try {
        const {id} = req.params
        const product = await Product.findByIdAndUpdate(id,req.body)
        if(!product){
           return res.status(404).json({message:`cant find the product with ${id}`})
        }
        res.status(200).json(product)
    } catch (error) {
        res.status(500).json({message:error.message})
    }
})
//delete product with id
app.delete('/product/:id', async(req,res)=>{
    try {
        const {id} = req.params
        const product = await Product.findByIdAndDelete(id, req.body)
        if(!product){
            return res.status(404).json({message:`cant find the product with ${id}`})
        }
        res.status(200).json(product)
    } catch (error) {
        res.status(500).json({message:error.message})
    }
})
app.post('/product',async(req,res)=>{
    try{
        const product = await Product.create(req.body)
        res.status(200).json(product);
    }catch(error){
        console.log(error.message);
        res.status(500).json({message:error.message})
    }
})

// HOW TO WE START THE LISTENING  TO THE SERVER
mongoose.connect('mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority')
.then(()=>{
    console.log('connect to MongoDb')
    app.listen(6000,()=>{
        console.log('node app api run in localhost:6000')
    }) // 1.app run in localhost:3000
}).catch((error)=>{
    console.log(error)
})
"""
        # MongoDB connection string detection
        mongo_uris = set(re.findall(r"mongodb(?:\+srv)?://[^\s'\"`<>]+", content))
        for uri in sorted(mongo_uris):
            try:
                ok = validate_mongodb_uri(uri)
                results.append("[VALID]" if ok else "[INVALID]")
            except Exception:
                results.append("[INVALID]")

        # Basic auth embedded in URL (user:pass@host)
        for uri in sorted(mongo_uris):
            try:
                p = urlparse(uri)
                if p.username or p.password:
                    user = unquote(p.username or "")
                    pw = unquote(p.password or "")
                    ok = validate_generic_secret_value(pw) and len(user.strip()) > 0
                    results.append("[VALID]" if ok else "[INVALID]")
            except Exception:
                results.append("[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        # Must not crash; output INVALID on unexpected error
        if not results:
            print("[INVALID]")
        else:
            for _ in results:
                print("[INVALID]")

if __name__ == "__main__":
    main()