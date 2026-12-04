const jwt = require('jsonwebtoken');
const BlacklistedToken = require('../models/BlacklistedToken');

module.exports = async (req, res, next) => {
    const token = req.headers['authorization']?.split(' ')[1];
    if (!token) return res.status(401).json({ error: 'No token provided' });
    
    try {
        const blacklisted = await BlacklistedToken.findOne({ token });
        if (blacklisted) return res.status(401).json({ error: 'Token has been revoked' });
        
        req.user = jwt.verify(token, process.env.JWT_SECRET);
        req.token = token; // Pass token for logout
        next();
    } catch {
        res.status(401).json({ error: 'Invalid token' });
    }
};