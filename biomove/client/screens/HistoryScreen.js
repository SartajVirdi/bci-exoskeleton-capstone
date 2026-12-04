import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, TouchableOpacity, FlatList, ActivityIndicator } from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { Ionicons } from '@expo/vector-icons';
import { theme } from '../theme';
import api from '../utils/api';

export default function HistoryScreen({ navigation }) {
    const [history, setHistory] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        fetchHistory();
    }, []);

    const fetchHistory = async () => {
        try {
            const token = await AsyncStorage.getItem('token');
            if (token === 'DEMO_MODE_TOKEN') {
                setHistory([
                    { _id: '1', timestamp: new Date().toISOString(), predictedAction: 'GRIP', confidenceScore: 0.94 },
                    { _id: '2', timestamp: new Date(Date.now() - 3600000).toISOString(), predictedAction: 'LIFT', confidenceScore: 0.88 },
                    { _id: '3', timestamp: new Date(Date.now() - 7200000).toISOString(), predictedAction: 'RELEASE', confidenceScore: 0.91 },
                ]);
                return;
            }

            const res = await api.get('/history');
            setHistory(res.data);
        } catch (e) {
            console.log(e);
        } finally {
            setLoading(false);
        }
    };

    const renderAnalyticsHeader = () => {
        if (history.length === 0) return null;
        const avgConf = history.reduce((acc, curr) => acc + curr.confidenceScore, 0) / history.length;
        
        // Find most frequent action
        const counts = {};
        let mostFreq = '';
        let maxCount = 0;
        history.forEach(item => {
            counts[item.predictedAction] = (counts[item.predictedAction] || 0) + 1;
            if (counts[item.predictedAction] > maxCount) {
                maxCount = counts[item.predictedAction];
                mostFreq = item.predictedAction;
            }
        });

        const correctCount = history.filter(h => h.isCorrect === true).length;
        const falseCount = history.filter(h => h.isCorrect === false).length;
        const accuracy = correctCount + falseCount > 0 ? (correctCount / (correctCount + falseCount)) * 100 : null;

        return (
            <View style={styles.analyticsContainer}>
                <Text style={styles.analyticsTitle}>Session Analytics</Text>
                
                <View style={styles.statGrid}>
                    <View style={styles.statBox}>
                        <Text style={styles.statValue}>{history.length}</Text>
                        <Text style={styles.statLabel}>Total Samples</Text>
                    </View>
                    <View style={styles.statBox}>
                        <Text style={styles.statValue}>{Math.round(avgConf * 100)}%</Text>
                        <Text style={styles.statLabel}>Avg Confidence</Text>
                    </View>
                    <View style={styles.statBox}>
                        <Text style={styles.statValue}>{mostFreq}</Text>
                        <Text style={styles.statLabel}>Most Frequent</Text>
                    </View>
                    <View style={styles.statBox}>
                        <Text style={styles.statValue}>{accuracy !== null ? `${Math.round(accuracy)}%` : '--'}</Text>
                        <Text style={styles.statLabel}>User Accuracy</Text>
                    </View>
                </View>
            </View>
        );
    };

    const renderItem = ({ item }) => {
        const date = new Date(item.timestamp).toLocaleDateString();
        const time = new Date(item.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        const confColor = item.confidenceScore >= 0.85 ? theme.success : item.confidenceScore >= 0.7 ? theme.warning : theme.danger;

        return (
            <View style={styles.historyCard}>
                <View style={styles.iconBox}>
                    <Ionicons name="hardware-chip-outline" size={24} color={theme.accentDark} />
                </View>
                <View style={styles.details}>
                    <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                        <Text style={styles.action}>{item.predictedAction}</Text>
                        {item.isCorrect === true && <Text style={styles.badgeCorrect}> ✅</Text>}
                        {item.isCorrect === false && <Text style={styles.badgeIncorrect}> ❌</Text>}
                    </View>
                    <Text style={styles.time}>{date} • {time}</Text>
                    {item.inferenceTimeMs && <Text style={styles.latency}>Latency: {item.inferenceTimeMs}ms</Text>}
                </View>
                <View style={styles.confBox}>
                    <Text style={[styles.confScore, { color: confColor }]}>{Math.round(item.confidenceScore * 100)}%</Text>
                </View>
            </View>
        );
    };

    return (
        <View style={styles.container}>
            <View style={styles.header}>
                <TouchableOpacity onPress={() => navigation.goBack()} style={styles.backBtn}>
                    <Ionicons name="arrow-back" size={24} color={theme.textDark} />
                </TouchableOpacity>
                <Text style={styles.title}>Session History</Text>
                <View style={{ width: 24 }} />
            </View>

            {loading ? (
                <View style={styles.center}><ActivityIndicator size="large" color={theme.accentDark} /></View>
            ) : history.length === 0 ? (
                <View style={styles.center}><Text style={styles.emptyText}>No predictions yet</Text></View>
            ) : (
                <FlatList
                    data={history}
                    keyExtractor={(item) => item._id}
                    ListHeaderComponent={renderAnalyticsHeader}
                    renderItem={renderItem}
                    contentContainerStyle={{ paddingBottom: 20 }}
                />
            )}
        </View>
    );
}

const styles = StyleSheet.create({
    container: { flex: 1, backgroundColor: theme.backgroundLight, paddingHorizontal: 20 },
    center: { flex: 1, justifyContent: 'center', alignItems: 'center' },
    header: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginTop: 40, marginBottom: 20 },
    title: { fontSize: 20, fontWeight: '700', color: theme.textDark },
    emptyText: { color: theme.textMuted, fontSize: 16 },
    
    analyticsContainer: { backgroundColor: theme.accentDark, borderRadius: 16, padding: 20, marginBottom: 20 },
    analyticsTitle: { color: '#fff', fontSize: 16, fontWeight: '600', marginBottom: 15, opacity: 0.9 },
    statGrid: { flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'space-between', gap: 15 },
    statBox: { width: '45%', backgroundColor: 'rgba(255,255,255,0.15)', borderRadius: 12, padding: 12 },
    statValue: { color: '#fff', fontSize: 22, fontWeight: '800', marginBottom: 4 },
    statLabel: { color: '#fff', fontSize: 11, opacity: 0.8, textTransform: 'uppercase', letterSpacing: 1 },

    historyCard: { flexDirection: 'row', alignItems: 'center', backgroundColor: '#fff', padding: 15, borderRadius: 16, marginBottom: 15, shadowColor: '#000', shadowOffset: {width: 0, height: 2}, shadowOpacity: 0.05, shadowRadius: 5, elevation: 2 },
    iconBox: { width: 50, height: 50, borderRadius: 25, backgroundColor: theme.accent, justifyContent: 'center', alignItems: 'center', marginRight: 15 },
    details: { flex: 1 },
    action: { fontSize: 16, fontWeight: '700', color: theme.textDark },
    badgeCorrect: { fontSize: 12 },
    badgeIncorrect: { fontSize: 12 },
    time: { fontSize: 12, color: theme.textMuted, marginTop: 4 },
    latency: { fontSize: 11, color: theme.textMuted, fontStyle: 'italic', marginTop: 2 },
    confBox: { alignItems: 'flex-end' },
    confScore: { fontSize: 16, fontWeight: '800' }
});
