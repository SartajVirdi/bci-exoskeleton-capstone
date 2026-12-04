import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, TouchableOpacity, Slider } from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { Ionicons } from '@expo/vector-icons';
import { theme } from '../theme';

export default function SettingsScreen({ navigation }) {
    const [threshold, setThreshold] = useState(80);

    useEffect(() => {
        AsyncStorage.getItem('confidenceThreshold').then(t => {
            if (t) setThreshold(parseInt(t));
        });
    }, []);

    const saveThreshold = async (val) => {
        setThreshold(val);
        await AsyncStorage.setItem('confidenceThreshold', val.toString());
    };

    return (
        <View style={styles.container}>
            <View style={styles.header}>
                <TouchableOpacity onPress={() => navigation.goBack()} style={styles.backBtn}>
                    <Ionicons name="arrow-back" size={24} color={theme.textDark} />
                </TouchableOpacity>
                <Text style={styles.title}>Settings</Text>
                <View style={{ width: 24 }} />
            </View>

            <View style={styles.card}>
                <Text style={styles.settingTitle}>Execution Confidence Threshold</Text>
                <Text style={styles.settingDesc}>
                    Predictions with confidence below this threshold will not display the "Execute" button, requiring re-analysis.
                </Text>
                
                <Text style={styles.thresholdValue}>{threshold}%</Text>
                
                {/* Fallback to simple buttons if Slider is not available, but usually Slider is imported from '@react-native-community/slider'. Since we didn't install it, we'll use a custom pseudo-slider or simple +/- buttons. Let's use +/- buttons to avoid dependencies */}
                
                <View style={styles.adjustRow}>
                    <TouchableOpacity style={styles.adjustBtn} onPress={() => saveThreshold(Math.max(20, threshold - 5))}>
                        <Ionicons name="remove" size={24} color="#fff" />
                    </TouchableOpacity>
                    
                    <TouchableOpacity style={styles.adjustBtn} onPress={() => saveThreshold(Math.min(100, threshold + 5))}>
                        <Ionicons name="add" size={24} color="#fff" />
                    </TouchableOpacity>
                </View>
            </View>
        </View>
    );
}

const styles = StyleSheet.create({
    container: { flex: 1, backgroundColor: theme.backgroundLight, padding: 20 },
    header: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginTop: 40, marginBottom: 20 },
    title: { fontSize: 20, fontWeight: '700', color: theme.textDark },
    card: { backgroundColor: '#fff', borderRadius: 16, padding: 20, shadowColor: '#000', shadowOffset: {width: 0, height: 2}, shadowOpacity: 0.05, shadowRadius: 5, elevation: 2 },
    settingTitle: { fontSize: 18, fontWeight: '700', color: theme.textDark, marginBottom: 8 },
    settingDesc: { fontSize: 13, color: theme.textMuted, marginBottom: 30, lineHeight: 20 },
    thresholdValue: { fontSize: 48, fontWeight: '800', color: theme.accentDark, textAlign: 'center', marginBottom: 30 },
    adjustRow: { flexDirection: 'row', justifyContent: 'space-around' },
    adjustBtn: { width: 60, height: 60, borderRadius: 30, backgroundColor: theme.accentDark, justifyContent: 'center', alignItems: 'center' }
});
