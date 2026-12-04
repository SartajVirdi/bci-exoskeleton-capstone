import React, { useState, useEffect } from 'react';
import {
    View, Text, TextInput, TouchableOpacity,
    StyleSheet, Alert, ActivityIndicator, KeyboardAvoidingView, Platform
} from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { Ionicons } from '@expo/vector-icons';
import { theme } from '../theme';
import { isBiometricAvailable, loginWithBiometric } from '../utils/biometric';
import api from '../utils/api';

export default function LoginScreen({ navigation }) {
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [loading, setLoading] = useState(false);
    const [showPassword, setShowPassword] = useState(false);

    useEffect(() => {
        // Auto-trigger biometric if configured
        checkAndPromptBiometric();
    }, []);

    const checkAndPromptBiometric = async () => {
        const token = await AsyncStorage.getItem('token');
        const bioSet = await AsyncStorage.getItem('useBiometrics');
        if (token && bioSet === 'true') {
            const bioAvailable = await isBiometricAvailable();
            if (bioAvailable) {
                const result = await loginWithBiometric();
                if (result.success) {
                    navigation.replace('Main');
                }
            }
        }
    };

    const handleLogin = async () => {
        if (!email || !password) return Alert.alert('Error', 'Fill in all fields');
        setLoading(true);
        try {
            const res = await api.post('/auth/login', { email, password });
            await AsyncStorage.setItem('token', res.data.token);
            await AsyncStorage.setItem('user', JSON.stringify(res.data.user));

            // Ask about biometrics if supported but not configured yet
            const bioAvail = await isBiometricAvailable();
            const bioSet = await AsyncStorage.getItem('useBiometrics');
            if (bioAvail && !bioSet) {
                Alert.alert(
                    'Setup Fingerprint',
                    'Would you like to securely log in with your fingerprint next time?',
                    [
                        {
                            text: 'Not Now', onPress: () => {
                                AsyncStorage.setItem('useBiometrics', 'false');
                                navigation.replace('Main');
                            }, style: 'cancel'
                        },
                        {
                            text: 'Enable', onPress: () => {
                                AsyncStorage.setItem('useBiometrics', 'true');
                                navigation.replace('Main');
                            }
                        }
                    ]
                );
            } else {
                navigation.replace('Main');
            }
        } catch (err) {
            Alert.alert('Login Failed', err.response?.data?.error || 'Something went wrong');
        } finally {
            setLoading(false);
        }
    };
    return (
        <KeyboardAvoidingView
            style={styles.container}
            behavior={Platform.OS === 'ios' ? 'padding' : undefined}
        >
            <View style={styles.topSection}>
                <View style={styles.avatarContainer}>
                    <Ionicons name="person" size={50} color={theme.background} />
                </View>
            </View>

            <View style={styles.bottomSection}>
                <View style={styles.form}>
                    <View style={styles.inputWrapper}>
                        <Ionicons name="mail-outline" size={20} color={theme.textDark} style={styles.icon} />
                        <TextInput
                            style={styles.input}
                            placeholder="Enter your email"
                            placeholderTextColor={theme.textMuted}
                            value={email}
                            onChangeText={setEmail}
                            keyboardType="email-address"
                            autoCapitalize="none"
                        />
                    </View>

                    <View style={styles.inputWrapper}>
                        <Ionicons name="lock-closed-outline" size={20} color={theme.textDark} style={styles.icon} />
                        <TextInput
                            style={styles.input}
                            placeholder="Enter your password"
                            placeholderTextColor={theme.textMuted}
                            value={password}
                            onChangeText={setPassword}
                            secureTextEntry={!showPassword}
                        />
                        <TouchableOpacity onPress={() => setShowPassword(!showPassword)} style={styles.eyeIcon}>
                            <Ionicons name={showPassword ? "eye-off-outline" : "eye-outline"} size={20} color={theme.textDark} />
                        </TouchableOpacity>
                    </View>

                    <View style={styles.optionsRow}>
                        <View style={styles.rememberMe}>
                            <View style={styles.checkbox} />
                            <Text style={styles.rememberText}>Remember me</Text>
                        </View>
                        <TouchableOpacity>
                            <Text style={styles.forgotText}>Forgot Password?</Text>
                        </TouchableOpacity>
                    </View>

                    <TouchableOpacity
                        style={styles.loginBtn}
                        onPress={handleLogin}
                        disabled={loading}
                    >
                        {loading
                            ? <ActivityIndicator color={theme.background} />
                            : <Text style={styles.loginBtnText}>Sign In</Text>
                        }
                    </TouchableOpacity>
                </View>

                <TouchableOpacity onPress={() => navigation.navigate('Register')} style={styles.signupContainer}>
                    <Text style={styles.signupText}>Don&apos;t have an account? <Text style={styles.signupAccent}>Sign Up</Text></Text>
                </TouchableOpacity>
            </View>
        </KeyboardAvoidingView>
    );
}

const styles = StyleSheet.create({
    container: { flex: 1, backgroundColor: theme.background },
    topSection: { flex: 0.4, backgroundColor: theme.accent, borderBottomLeftRadius: 30, borderBottomRightRadius: 30, zIndex: 1, alignItems: 'center', justifyContent: 'flex-end' },
    avatarContainer: { width: 100, height: 100, borderRadius: 50, backgroundColor: theme.backgroundLight, justifyContent: 'center', alignItems: 'center', marginBottom: -50, shadowColor: '#000', shadowOffset: { width: 0, height: 4 }, shadowOpacity: 0.3, shadowRadius: 5, elevation: 8 },
    bottomSection: { flex: 0.6, backgroundColor: theme.background, paddingTop: 80, paddingHorizontal: 30, justifyContent: 'space-between' },
    form: { flex: 1 },
    inputWrapper: { flexDirection: 'row', alignItems: 'center', backgroundColor: theme.backgroundLight, borderRadius: 25, paddingHorizontal: 20, marginBottom: 20, height: 50 },
    icon: { marginRight: 10 },
    input: { flex: 1, color: theme.textDark, fontSize: 15 },
    eyeIcon: { padding: 5 },
    optionsRow: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 40, paddingHorizontal: 5 },
    rememberMe: { flexDirection: 'row', alignItems: 'center' },
    checkbox: { width: 16, height: 16, backgroundColor: theme.textMuted, borderRadius: 3, marginRight: 8, opacity: 0.5 },
    rememberText: { color: theme.textMuted, fontSize: 13 },
    forgotText: { color: theme.textMuted, fontSize: 13 },
    loginBtn: { backgroundColor: theme.accent, borderRadius: 25, height: 55, alignItems: 'center', justifyContent: 'center', shadowColor: theme.accent, shadowOffset: { width: 0, height: 4 }, shadowOpacity: 0.3, shadowRadius: 5 },
    loginBtnText: { color: theme.background, fontSize: 16, fontWeight: '700' },
    signupContainer: { alignItems: 'center', paddingBottom: 15 },
    signupText: { color: theme.textMuted, fontSize: 14 },
    signupAccent: { color: theme.textLight, fontWeight: '600' },
});