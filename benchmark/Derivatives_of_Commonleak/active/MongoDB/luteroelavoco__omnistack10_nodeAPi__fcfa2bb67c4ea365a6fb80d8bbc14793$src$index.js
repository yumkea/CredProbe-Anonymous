const express = require('express');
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


