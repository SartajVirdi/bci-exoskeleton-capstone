import React, { useState } from 'react';
import {
    View, Text, TouchableOpacity, ScrollView,
    StyleSheet, ActivityIndicator
} from 'react-native';
import { theme } from '../theme';
import api from '../utils/api';

const STATUS_CONFIG = {
    idle: { color: theme.textMuted, icon: '⏳', label: 'Awaiting confirmation' },
    executing: { color: theme.warning, icon: '⚙️', label: 'Executing...' },
    success: { color: theme.success, icon: '✅', label: 'Movement Executed!' },
    failed: { color: theme.danger, icon: '❌', label: 'Execution Failed' },
};

export default function ExecutionScreen({ route, navigation }) {
    const { action, historyId } = route.params ?? { action: 'GRIP' };
    const [status, setStatus] = useState('idle');
    const [loading, setLoading] = useState(false);
    const [log, setLog] = useState([]);
    const [feedbackSubmitted, setFeedbackSubmitted] = useState(false);
    
    // Command Queue States
    const [queue, setQueue] = useState([]);
    const [isExecutingQueue, setIsExecutingQueue] = useState(false);

    // Instead of executing immediately, we queue it
    const queueAction = () => {
        setQueue(prev => [...prev, action]);
        setStatus('idle');
    };

    const executeSequence = async () => {
        setIsExecutingQueue(true);
        setStatus('executing');
        setLoading(true);

        for (let i = 0; i < queue.length; i++) {
            const currentAction = queue[i];
            try {
                const res = await api.post('/move', { action: currentAction });
                setLog(prev => [
                    { time: new Date().toLocaleTimeString(), action: res.data.action, status: res.data.status },
                    ...prev
                ]);
            } catch {
                setLog(prev => [
                    { time: new Date().toLocaleTimeString(), action: currentAction, status: 'FAILED' },
                    ...prev
                ]);
            }
            // Wait 1 second between actions
            await new Promise(r => setTimeout(r, 1000));
        }

        setStatus('success');
        setLoading(false);
        setIsExecutingQueue(false);
        setQueue([]); // clear queue when done
    };

    const emergencyStop = async () => {
        setIsExecutingQueue(false);
        setLoading(false);
        setQueue([]);
        setStatus('failed');
        
        try {
            await api.post('/move', { action: 'STOP' });
            setLog(prev => [
                { time: new Date().toLocaleTimeString(), action: 'EMERGENCY STOP', status: 'ABORTED' },
                ...prev
            ]);
        } catch (e) {
            console.log(e);
        }
    };

    const submitFeedback = async (isCorrect) => {
        if (!historyId) return;
        try {
            await api.patch(`/history/${historyId}`, { isCorrect });
            setFeedbackSubmitted(true);
        } catch (e) {
            console.log(e);
        }
    };

    const s = STATUS_CONFIG[status];

    return (
        <ScrollView style={styles.container}>
            {/* Header */}
            <View style={styles.header}>
                <TouchableOpacity onPress={() => navigation.goBack()} style={styles.backBtn}>
                    <Text style={styles.backText}>← Back</Text>
                </TouchableOpacity>
                <Text style={styles.title}>Movement Execution</Text>
            </View>

            {/* Action Card */}
            <View style={styles.actionCard}>
                <Text style={styles.actionLabel}>Pending Command</Text>
                <Text style={styles.actionText}>{action}</Text>
            </View>

            {/* Status Display */}
            <View style={[styles.statusBox, { borderColor: s.color }]}>
                {loading
                    ? <ActivityIndicator size="large" color={theme.warning} />
                    : <Text style={styles.statusIcon}>{s.icon}</Text>
                }
                <Text style={[styles.statusLabel, { color: s.color }]}>{s.label}</Text>
            </View>

            {/* AI Accuracy Feedback */}
            {status === 'success' && !feedbackSubmitted && historyId && (
                <View style={styles.feedbackBox}>
                    <Text style={styles.feedbackTitle}>Was this prediction correct?</Text>
                    <View style={styles.feedbackRow}>
                        <TouchableOpacity style={[styles.fbBtn, { backgroundColor: theme.success }]} onPress={() => submitFeedback(true)}>
                            <Text style={styles.fbBtnText}>👍 Yes</Text>
                        </TouchableOpacity>
                        <TouchableOpacity style={[styles.fbBtn, { backgroundColor: theme.danger }]} onPress={() => submitFeedback(false)}>
                            <Text style={styles.fbBtnText}>👎 No</Text>
                        </TouchableOpacity>
                    </View>
                </View>
            )}

            {feedbackSubmitted && (
                <Text style={styles.feedbackThanks}>Thank you! Feedback saved for retraining. 🧠</Text>
            )}

            {/* Command Queue */}
            {queue.length > 0 && (
                <View style={styles.queueBox}>
                    <Text style={styles.queueTitle}>Queued Commands ({queue.length})</Text>
                    <Text style={styles.queueList}>{queue.join(' ➔ ')}</Text>
                </View>
            )}

            {/* Buttons */}
            {!isExecutingQueue ? (
                <>
                    <TouchableOpacity
                        style={[styles.execBtn, { backgroundColor: theme.accentDark }]}
                        onPress={queueAction}
                    >
                        <Text style={styles.execBtnText}>➕ Queue Command</Text>
                    </TouchableOpacity>

                    {queue.length > 0 && (
                        <TouchableOpacity
                            style={[styles.execBtn, { backgroundColor: theme.success }]}
                            onPress={executeSequence}
                        >
                            <Text style={styles.execBtnText}>⚡ Execute Sequence</Text>
                        </TouchableOpacity>
                    )}
                </>
            ) : (
                <TouchableOpacity
                    style={[styles.execBtn, { backgroundColor: theme.danger, paddingVertical: 24 }]}
                    onPress={emergencyStop}
                >
                    <Text style={[styles.execBtnText, { fontSize: 24, textTransform: 'uppercase' }]}>🚨 EMERGENCY STOP 🚨</Text>
                </TouchableOpacity>
            )}

            {/* Re-analyze */}
            <TouchableOpacity
                style={styles.reanalyzeBtn}
                onPress={() => navigation.navigate('Prediction')}
            >
                <Text style={styles.reanalyzeBtnText}>🔄 Re-Analyze</Text>
            </TouchableOpacity>

            {/* Execution Log */}
            {log.length > 0 && (
                <View style={styles.logBox}>
                    <Text style={styles.logTitle}>Execution Log</Text>
                    {log.map((entry, i) => (
                        <View key={i} style={styles.logRow}>
                            <Text style={styles.logTime}>{entry.time}</Text>
                            <Text style={styles.logAction}>{entry.action}</Text>
                            <Text style={[styles.logStatus, { color: theme.success }]}>{entry.status}</Text>
                        </View>
                    ))}
                </View>
            )}
            
            <View style={{ height: 40 }} />
        </ScrollView>
    );
}

const styles = StyleSheet.create({
    container: { flex: 1, backgroundColor: theme.backgroundLight, padding: 20 },
    header: { marginTop: 50, marginBottom: 30 },
    backBtn: { marginBottom: 10 },
    backText: { color: theme.accentDark, fontSize: 15, fontWeight: '600' },
    title: { fontSize: 24, fontWeight: '700', color: theme.textDark },
    actionCard: { backgroundColor: theme.cardLight, borderRadius: 16, padding: 24, alignItems: 'center', marginBottom: 20, shadowColor: '#000', shadowOffset: {width: 0, height: 2}, shadowOpacity: 0.05, shadowRadius: 5, elevation: 2 },
    actionLabel: { color: theme.textMuted, fontSize: 13, marginBottom: 8 },
    actionText: { fontSize: 36, fontWeight: '800', color: theme.accentDark },
    statusBox: { backgroundColor: theme.cardLight, borderRadius: 16, padding: 24, alignItems: 'center', marginBottom: 20, borderWidth: 2, minHeight: 120, justifyContent: 'center' },
    statusIcon: { fontSize: 40, marginBottom: 10 },
    statusLabel: { fontSize: 16, fontWeight: '600' },
    
    feedbackBox: { backgroundColor: '#eef2f5', borderRadius: 12, padding: 15, alignItems: 'center', marginBottom: 20 },
    feedbackTitle: { fontSize: 14, fontWeight: '600', color: theme.textDark, marginBottom: 10 },
    feedbackRow: { flexDirection: 'row', justifyContent: 'center', gap: 15 },
    fbBtn: { paddingVertical: 10, paddingHorizontal: 25, borderRadius: 20 },
    fbBtnText: { color: '#fff', fontWeight: '700', fontSize: 16 },
    feedbackThanks: { textAlign: 'center', color: theme.textMuted, fontSize: 14, fontStyle: 'italic', marginBottom: 20 },
    
    execBtn: { backgroundColor: theme.success, borderRadius: 12, padding: 18, alignItems: 'center', marginBottom: 12 },
    execBtnDisabled: { opacity: 0.5 },
    execBtnText: { color: '#fff', fontSize: 16, fontWeight: '700' },
    
    queueBox: { backgroundColor: theme.cardLight, borderRadius: 12, padding: 16, marginBottom: 20, borderWidth: 1, borderColor: theme.borderLight },
    queueTitle: { color: theme.textMuted, fontSize: 12, fontWeight: '700', textTransform: 'uppercase', letterSpacing: 1, marginBottom: 8 },
    queueList: { color: theme.accentDark, fontSize: 16, fontWeight: '600' },

    reanalyzeBtn: { borderRadius: 12, padding: 16, alignItems: 'center', borderWidth: 1, borderColor: theme.borderLight, marginBottom: 24 },
    reanalyzeBtnText: { color: theme.textMuted, fontSize: 15 },
    logBox: { backgroundColor: theme.cardLight, borderRadius: 12, padding: 16, shadowColor: '#000', shadowOffset: {width: 0, height: 2}, shadowOpacity: 0.05, shadowRadius: 5, elevation: 2 },
    logTitle: { color: theme.textMuted, fontSize: 12, fontWeight: '600', letterSpacing: 1, textTransform: 'uppercase', marginBottom: 12 },
    logRow: { flexDirection: 'row', justifyContent: 'space-between', paddingVertical: 6, borderBottomWidth: 1, borderBottomColor: theme.borderLight },
    logTime: { color: theme.textMuted, fontSize: 12 },
    logAction: { color: theme.textDark, fontSize: 13, fontWeight: '600' },
    logStatus: { fontSize: 12, fontWeight: '500' },
});