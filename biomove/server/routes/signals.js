const router = require('express').Router();
const authMiddleware = require('../middleware/auth');

router.get('/', authMiddleware, (req, res) => {
  const quality = ['stable', 'moderate', 'noisy'];
  res.json({
    eeg: parseFloat((Math.random() * 100).toFixed(2)),
    emg: parseFloat((Math.random() * 80).toFixed(2)),
    eog: parseFloat((Math.random() * 60).toFixed(2)),
    ecg: parseFloat((70 + Math.random() * 20).toFixed(2)),
    quality: quality[Math.floor(Math.random() * 3)]
  });
});

module.exports = router;
