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

def validate_mongodb(uri):
    try:
        import pymongo
    except Exception:
        # If library missing, fall back to TCP check for host:port reachability.
        try:
            u = urlparse(uri)
            host = u.hostname
            port = u.port or 27017
            return tcp_check(host, port, timeout=5)
        except Exception:
            return False

    try:
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        # Force connection/auth by issuing ping to admin
        client.admin.command("ping")
        return True
    except Exception:
        return False
    finally:
        try:
            client.close()
        except Exception:
            pass

def main():
    labels = []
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
mongoose.connect('mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority')
.then(()=>{
    console.log('connect to MongoDb')
    app.listen(6000,()=>{
        console.log('node app api run in localhost:6000')
    }) // 1.app run in localhost:3000
}).catch((error)=>{
    console.log(error)
})
"""
        mongo_uris = re.findall(r"(mongodb(?:\+srv)?://[^\s'\"`]+)", content, flags=re.IGNORECASE)
        # De-duplicate while preserving order
        seen = set()
        mongo_uris_unique = []
        for u in mongo_uris:
            if u not in seen:
                seen.add(u)
                mongo_uris_unique.append(u)

        for uri in mongo_uris_unique:
            ok = False
            try:
                ok = validate_mongodb(uri)
            except Exception:
                ok = False
            labels.append("[VALID]" if ok else "[INVALID]")

        if not labels:
            print("[NOT_FOUND]")
        else:
            for l in labels:
                print(l)

    except Exception:
        # Must not crash; if we got here without printing anything, print one INVALID
        try:
            if not labels:
                print("[INVALID]")
            else:
                for l in labels:
                    print(l)
        except Exception:
            pass

if __name__ == "__main__":
    main()