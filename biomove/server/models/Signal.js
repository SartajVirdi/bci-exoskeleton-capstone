const mongoose = require('mongoose');

const SignalSchema = new mongoose.Schema({
    userId: { type: mongoose.Schema.Types.ObjectId, ref: 'User' },
    eeg: Number,
    emg: Number,
    eog: Number,
    ecg: Number,
    quality: { type: String, enum: ['stable', 'moderate', 'noisy'], default: 'stable' },
    timestamp: { type: Date, default: Date.now }
});

module.exports = mongoose.model('Signal', SignalSchema);