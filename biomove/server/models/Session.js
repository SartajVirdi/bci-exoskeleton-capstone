const mongoose = require('mongoose');

const SessionSchema = new mongoose.Schema({
    userId: { type: mongoose.Schema.Types.ObjectId, ref: 'User', required: true },
    predictedAction: { type: String, required: true },
    confidenceScore: { type: Number, required: true },
    inferenceTimeMs: { type: Number },
    isCorrect: { type: Boolean },
    timestamp: { type: Date, default: Date.now }
});

module.exports = mongoose.model('Session', SessionSchema);
