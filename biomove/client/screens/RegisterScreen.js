import React, { useState } from 'react';
import {
    View, Text, TextInput, TouchableOpacity,
    StyleSheet, Alert, ActivityIndicator, KeyboardAvoidingView, Platform
} from 'react-native';
import { theme } from '../theme';
import api from '../utils/api';

export default function RegisterScreen({ navigation }) {
    const [name, setName] = useState('');
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [loading, setLoading] = useState(false);

    const handleRegister = async () => {
        if (!name || !email || !password)
            return Alert.alert('Error', 'All fields are required');
        if (password.length < 6)
            return Alert.alert('Error', 'Password must be at least 6 characters');
        setLoading(true);
        try {
            await api.post('/auth/register', { name, email, password });
            Alert.alert('Success', 'Account created! Please log in.', [
                { text: 'OK', onPress: () => navigation.navigate('Login') }
            ]);
        } catch (err) {
            Alert.alert('Registration Failed', err.response?.data?.error || 'Try again');
        } finally {
            setLoading(false);
        }
    };

    return (
        <KeyboardAvoidingView
            style={styles.container}
            behavior={Platform.OS === 'ios' ? 'padding' : undefined}
        >
            <View style={styles.header}>
                <Text style={styles.logo}>🧠 BioMove</Text>
                <Text style={styles.subtitle}>Create your account</Text>
            </View>

            <View style={styles.form}>
                <Text style={styles.label}>Full Name</Text>
                <TextInput style={styles.input} placeholder="John Doe" placeholderTextColor={theme.textMuted}
                    value={name} onChangeText={setName} />

                <Text style={styles.label}>Email</Text>
                <TextInput style={styles.input} placeholder="you@example.com" placeholderTextColor={theme.textMuted}
                    value={email} onChangeText={setEmail} keyboardType="email-address" autoCapitalize="none" />

                <Text style={styles.label}>Password</Text>
                <TextInput style={styles.input} placeholder="Min 6 characters" placeholderTextColor={theme.textMuted}
                    value={password} onChangeText={setPassword} secureTextEntry />

                <TouchableOpacity style={styles.btn} onPress={handleRegister} disabled={loading}>
                    {loading
                        ? <ActivityIndicator color="#fff" />
                        : <Text style={styles.btnText}>Create Account</Text>
                    }
                </TouchableOpacity>

                <TouchableOpacity onPress={() => navigation.navigate('Login')}>
                    <Text style={styles.link}>Already have an account? <Text style={styles.linkAccent}>Log In</Text></Text>
                </TouchableOpacity>
            </View>
        </KeyboardAvoidingView>
    );
}

const styles = StyleSheet.create({
    container: { flex: 1, backgroundColor: theme.background, justifyContent: 'center', padding: 24 },
    header: { alignItems: 'center', marginBottom: 40 },
    logo: { fontSize: 32, fontWeight: '700', color: theme.text },
    subtitle: { fontSize: 14, color: theme.textMuted, marginTop: 6 },
    form: { backgroundColor: theme.card, borderRadius: 16, padding: 24, borderWidth: 1, borderColor: theme.border },
    label: { color: theme.textMuted, fontSize: 13, marginBottom: 6, marginTop: 12 },
    input: { backgroundColor: theme.background, color: theme.text, borderRadius: 10, padding: 14, fontSize: 15, borderWidth: 1, borderColor: theme.border },
    btn: { backgroundColor: theme.accent, borderRadius: 10, padding: 16, alignItems: 'center', marginTop: 20 },
    btnText: { color: '#fff', fontSize: 16, fontWeight: '600' },
    link: { color: theme.textMuted, textAlign: 'center', marginTop: 20, fontSize: 13 },
    linkAccent: { color: theme.accent },
});