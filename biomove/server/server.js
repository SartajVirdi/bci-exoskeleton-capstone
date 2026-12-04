const express = require('express');
const mongoose = require('mongoose');
const cors = require('cors');
require('dotenv').config();

const app = express();
app.use(cors());
app.use(express.json());

mongoose.connect(process.env.MONGO_URI)
    .then(() => console.log('✅ MongoDB connected'))
    .catch(err => console.log('❌ DB Error:', err));

app.use('/api/auth', require('./routes/auth'));
app.use('/api/signals', require('./routes/signals'));
app.use('/api/results', require('./routes/results'));
app.use('/api/move', require('./routes/move'));
app.use('/api/history', require('./routes/history'));

app.listen(5000, () => console.log('🚀 Server running on port 5000'));