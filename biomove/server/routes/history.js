const router = require('express').Router();
const Session = require('../models/Session');
const authMiddleware = require('../middleware/auth');

// Get all history for user
router.get('/', authMiddleware, async (req, res) => {
    try {
        const history = await Session.find({ userId: req.user.id })
            .sort({ timestamp: -1 }); // Newest first
        res.json(history);
    } catch (err) {
        res.status(500).json({ error: err.message });
    }
});

// Create new session entry
router.post('/', authMiddleware, async (req, res) => {
    try {
        const { predictedAction, confidenceScore, inferenceTimeMs } = req.body;
        const session = new Session({
            userId: req.user.id,
            predictedAction,
            confidenceScore,
            inferenceTimeMs
        });
        await session.save();
        res.json(session);
    } catch (err) {
        res.status(500).json({ error: err.message });
    }
});

// Update session with user feedback (isCorrect)
router.patch('/:id', authMiddleware, async (req, res) => {
    try {
        const { isCorrect } = req.body;
        const session = await Session.findOneAndUpdate(
            { _id: req.params.id, userId: req.user.id },
            { isCorrect },
            { new: true }
        );
        if (!session) return res.status(404).json({ error: 'Session not found' });
        res.json(session);
    } catch (err) {
        res.status(500).json({ error: err.message });
    }
});

module.exports = router;
