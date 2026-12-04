const router = require('express').Router();
const authMiddleware = require('../middleware/auth');
const movements = ['GRIP', 'LIFT', 'LEFT', 'RIGHT', 'RELEASE'];

router.get('/', authMiddleware, (req, res) => {
    res.json({
        predicted: movements[Math.floor(Math.random() * movements.length)],
        confidence: parseFloat((0.70 + Math.random() * 0.30).toFixed(2))
    });
});

module.exports = router;