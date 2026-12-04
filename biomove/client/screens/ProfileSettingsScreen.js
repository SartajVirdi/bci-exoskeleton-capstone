import React, { useState, useEffect } from 'react';
import { View, Text, Switch, TouchableOpacity, StyleSheet, Alert, Image } from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { theme } from '../theme';
import { isBiometricAvailable } from '../utils/biometric';

export default function ProfileSettingsScreen({ navigation }) {
    const [user, setUser] = useState(null);
    const [biometricsEnabled, setBiometricsEnabled] = useState(false);
    const [biometricsSupported, setBiometricsSupported] = useState(false);

    useEffect(() => {
        loadSettings();
    }, []);

    const loadSettings = async () => {
        const u = await AsyncStorage.getItem('user');
        if (u) setUser(JSON.parse(u));

        const supported = await isBiometricAvailable();
        setBiometricsSupported(supported);

        const bioSet = await AsyncStorage.getItem('useBiometrics');
        if (bioSet === 'true') {
            setBiometricsEnabled(true);
        }
    };

    const toggleBiometrics = async (value) => {
        if (!biometricsSupported && value) {
            Alert.alert('Not Supported', 'Biometric login is not supported on this device.');
            return;
        }
        setBiometricsEnabled(value);
        await AsyncStorage.setItem('useBiometrics', value ? 'true' : 'false');
        if (value) {
            Alert.alert('Success', 'Fingerprint login enabled for next time.');
        }
    };

    const handleLogout = async () => {
        await AsyncStorage.removeItem('token');
        await AsyncStorage.removeItem('user');
        navigation.replace('Login');
    };

    return (
        <View style={styles.container}>
            <View style={styles.header}>
                <TouchableOpacity onPress={() => navigation.goBack()} style={styles.backBtn}>
                    <Text style={styles.backText}>← Back</Text>
                </TouchableOpacity>
                <Text style={styles.title}>Settings</Text>
                <View style={{ width: 50 }} />
            </View>

            <View style={styles.profileCard}>
                <View style={styles.avatar}>
                    <Text style={styles.avatarText}>{user?.name?.charAt(0) || 'U'}</Text>
                </View>
                <Text style={styles.name}>{user?.name || 'User'}</Text>
                <Text style={styles.email}>{user?.email || 'user@example.com'}</Text>
            </View>

            <View style={styles.section}>
                <Text style={styles.sectionTitle}>Security</Text>
                
                <View style={styles.settingRow}>
                    <View style={styles.settingInfo}>
                        <Text style={styles.settingLabel}>Fingerprint Login</Text>
                        <Text style={styles.settingDesc}>Use biometric authentication to sign in quickly.</Text>
                    </View>
                    <Switch
                        value={biometricsEnabled}
                        onValueChange={toggleBiometrics}
                        trackColor={{ false: theme.borderLight, true: theme.success }}
                        thumbColor="#fff"
                    />
                </View>
            </View>

            <TouchableOpacity style={styles.logoutBtn} onPress={handleLogout}>
                <Text style={styles.logoutText}>Log Out</Text>
            </TouchableOpacity>
        </View>
    );
}

const styles = StyleSheet.create({
    container: { flex: 1, backgroundColor: theme.backgroundLight },
    header: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', paddingHorizontal: 20, paddingTop: 50, paddingBottom: 20, backgroundColor: theme.cardLight, borderBottomWidth: 1, borderColor: theme.borderLight },
    backBtn: { padding: 5 },
    backText: { color: theme.textDark, fontSize: 16, fontWeight: '600' },
    title: { fontSize: 18, fontWeight: '700', color: theme.textDark },
    profileCard: { backgroundColor: theme.cardLight, alignItems: 'center', paddingVertical: 30, marginBottom: 20 },
    avatar: { width: 80, height: 80, borderRadius: 40, backgroundColor: theme.background, justifyContent: 'center', alignItems: 'center', marginBottom: 15 },
    avatarText: { fontSize: 32, color: theme.text, fontWeight: '700' },
    name: { fontSize: 22, fontWeight: '700', color: theme.textDark, marginBottom: 5 },
    email: { fontSize: 15, color: theme.textMuted },
    section: { backgroundColor: theme.cardLight, paddingHorizontal: 20, paddingVertical: 15, marginBottom: 20 },
    sectionTitle: { fontSize: 14, fontWeight: '600', color: theme.textMuted, textTransform: 'uppercase', marginBottom: 15, letterSpacing: 1 },
    settingRow: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', paddingVertical: 10 },
    settingInfo: { flex: 1, paddingRight: 20 },
    settingLabel: { fontSize: 16, fontWeight: '600', color: theme.textDark, marginBottom: 4 },
    settingDesc: { fontSize: 13, color: theme.textMuted, lineHeight: 18 },
    logoutBtn: { backgroundColor: theme.cardLight, paddingVertical: 15, alignItems: 'center', marginHorizontal: 20, borderRadius: 12, borderWidth: 1, borderColor: theme.danger },
    logoutText: { color: theme.danger, fontSize: 16, fontWeight: '600' }
});
