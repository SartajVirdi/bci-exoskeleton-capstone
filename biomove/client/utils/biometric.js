import * as LocalAuthentication from 'expo-local-authentication';
import AsyncStorage from '@react-native-async-storage/async-storage';

export async function isBiometricAvailable() {
    const hardware = await LocalAuthentication.hasHardwareAsync();
    const enrolled = await LocalAuthentication.isEnrolledAsync();
    return hardware && enrolled;
}

export async function loginWithBiometric() {
    const available = await isBiometricAvailable();
    if (!available) {
        return { success: false, error: 'Biometric not available on this device.' };
    }

    const biometricsEnabled = await AsyncStorage.getItem('useBiometrics');
    if (biometricsEnabled !== 'true') {
        return { success: false, error: 'Fingerprint login is disabled. Please enable it in Settings first after logging in with your password.' };
    }

    const token = await AsyncStorage.getItem('token');
    if (!token) {
        return { success: false, error: 'No previous session found. Please log in with email and password first.' };
    }

    const result = await LocalAuthentication.authenticateAsync({
        promptMessage: 'Use fingerprint to access BioMove',
        fallbackLabel: 'Use password instead',
        cancelLabel: 'Cancel',
        disableDeviceFallback: false,
    });

    if (result.success) {
        return { success: true };
    }
    return { success: false, error: 'Authentication failed or was cancelled.' };
}