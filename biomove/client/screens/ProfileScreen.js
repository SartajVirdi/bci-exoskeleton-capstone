import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, Switch, TouchableOpacity, ActivityIndicator } from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { Ionicons } from '@expo/vector-icons';
import { theme } from '../theme';
import api from '../utils/api';

export default function ProfileScreen({ navigation }) {
    const [user, setUser] = useState(null);
    const [sessionCount, setSessionCount] = useState(0);
    const [biometricEnabled, setBiometricEnabled] = useState(false);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        fetchProfile();
    }, []);

    const fetchProfile = async () => {
        try {
            const token = await AsyncStorage.getItem('token');
            const res = await api.get('/auth/profile');
            setUser(res.data.user);
            setSessionCount(res.data.sessionCount);
            setBiometricEnabled(res.data.user.biometricEnabled);
        } catch (err) {
            console.error(err);
            if (err.response && err.response.status === 401) {
                // Auto logout if token expired
                await AsyncStorage.removeItem('token');
                await AsyncStorage.removeItem('user');
                navigation.replace('Login');
            }
        } finally {
            setLoading(false);
        }
    };

    const toggleBiometric = async (val) => {
        setBiometricEnabled(val);
        try {
            const token = await AsyncStorage.getItem('token');
            if (token !== 'DEMO_MODE_TOKEN') {
                await api.patch('/auth/profile', { biometricEnabled: val });
            }
            await AsyncStorage.setItem('useBiometrics', val.toString());
        } catch (e) { }
    };

    const handleLogout = async () => {
        try {
            const token = await AsyncStorage.getItem('token');
            if (token !== 'DEMO_MODE_TOKEN') {
                await api.post('/auth/logout').catch(() => {}); // ignore API errors
            }
        } catch (e) {
            console.log(e);
        } finally {
            // ALWAYS clear token and kick to login
            await AsyncStorage.removeItem('token');
            await AsyncStorage.removeItem('user');
            navigation.replace('Login');
        }
    };

    if (loading) return <View style={styles.center}><ActivityIndicator size="large" color={theme.accentDark} /></View>;

    return (
        <View style={styles.container}>
            <View style={styles.header}>
                <TouchableOpacity onPress={() => navigation.goBack()} style={styles.backBtn}>
                    <Ionicons name="arrow-back" size={24} color={theme.textDark} />
                </TouchableOpacity>
                <Text style={styles.title}>Profile</Text>
                <View style={{ width: 24 }} />
            </View>

            <View style={styles.card}>
                <View style={styles.avatar}>
                    <Ionicons name="person" size={40} color={theme.background} />
                </View>
                <Text style={styles.name}>{user?.name}</Text>
                <Text style={styles.email}>{user?.email}</Text>

                <View style={styles.statsContainer}>
                    <View style={styles.statBox}>
                        <Text style={styles.statNum}>{sessionCount}</Text>
                        <Text style={styles.statLabel}>Total Sessions</Text>
                    </View>
                </View>
            </View>

            <View style={styles.settingsGroup}>
                <View style={styles.settingRow}>
                    <Text style={styles.settingText}>Enable Biometric Login</Text>
                    <Switch
                        value={biometricEnabled}
                        onValueChange={toggleBiometric}
                        trackColor={{ false: theme.borderLight, true: theme.success }}
                    />
                </View>
                <TouchableOpacity
                    style={[styles.settingRow, styles.settingRowDivider]}
                    onPress={() => navigation.navigate('Settings')}
                >
                    <Text style={styles.settingText}>Settings</Text>
                    <Ionicons name="chevron-forward" size={20} color={theme.textMuted} />
                </TouchableOpacity>
            </View>

            <TouchableOpacity style={styles.logoutBtn} onPress={handleLogout}>
                <Text style={styles.logoutText}>Logout</Text>
            </TouchableOpacity>
        </View>
    );
}

const styles = StyleSheet.create({
    container: { flex: 1, backgroundColor: theme.backgroundLight, padding: 20 },
    center: { flex: 1, justifyContent: 'center', alignItems: 'center' },
    header: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginTop: 40, marginBottom: 20 },
    title: { fontSize: 20, fontWeight: '700', color: theme.textDark },
    card: { backgroundColor: '#fff', borderRadius: 16, padding: 20, alignItems: 'center', shadowColor: '#000', shadowOffset: { width: 0, height: 2 }, shadowOpacity: 0.05, shadowRadius: 5, elevation: 2, marginBottom: 20 },
    avatar: { width: 80, height: 80, borderRadius: 40, backgroundColor: theme.accent, justifyContent: 'center', alignItems: 'center', marginBottom: 15 },
    name: { fontSize: 22, fontWeight: '700', color: theme.textDark },
    email: { fontSize: 14, color: theme.textMuted, marginBottom: 20 },
    statsContainer: { flexDirection: 'row', borderTopWidth: 1, borderTopColor: theme.borderLight, paddingTop: 15, width: '100%', justifyContent: 'center' },
    statBox: { alignItems: 'center' },
    statNum: { fontSize: 24, fontWeight: '800', color: theme.accentDark },
    statLabel: { fontSize: 12, color: theme.textMuted },
    settingsGroup: { backgroundColor: '#fff', borderRadius: 16, padding: 20, shadowColor: '#000', shadowOffset: { width: 0, height: 2 }, shadowOpacity: 0.05, shadowRadius: 5, elevation: 2 },
    settingRow: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
    settingRowDivider: { borderTopWidth: 1, borderTopColor: theme.borderLight, marginTop: 15, paddingTop: 15 },
    settingText: { fontSize: 16, color: theme.textDark, fontWeight: '500' },
    logoutBtn: { backgroundColor: theme.danger, padding: 16, borderRadius: 12, alignItems: 'center', marginTop: 30 },
    logoutText: { color: '#fff', fontWeight: '700', fontSize: 16 }
});
