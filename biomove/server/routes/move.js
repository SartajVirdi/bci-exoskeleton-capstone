const router = require('express').Router();
const authMiddleware = require('../middleware/auth');

router.post('/', authMiddleware, (req, res) => {
    const { action } = req.body;
    if (!action) return res.status(400).json({ error: 'No action provided' });
    res.json({ action, status: 'EXECUTED', timestamp: new Date() });
});

module.exports = router;