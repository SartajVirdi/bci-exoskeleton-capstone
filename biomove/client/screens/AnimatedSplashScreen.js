import React, { useEffect } from 'react';
import { View, Text, StyleSheet } from 'react-native';
import Animated, {
    useSharedValue,
    useAnimatedStyle,
    withTiming,
    withDelay,
    runOnJS
} from 'react-native-reanimated';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { theme } from '../theme';

export default function AnimatedSplashScreen({ navigation }) {
    const scale = useSharedValue(0.5);
    const opacity = useSharedValue(0);

    useEffect(() => {
        // Start animation
        scale.value = withTiming(1, { duration: 1000 });
        opacity.value = withTiming(1, { duration: 1000 }, () => {
            // After fade in, wait a bit then fade out
            opacity.value = withDelay(1000, withTiming(0, { duration: 500 }, () => {
                runOnJS(checkAuth)();
            }));
        });
    }, []);

    const checkAuth = async () => {
        const token = await AsyncStorage.getItem('token');
        if (token) {
            navigation.replace('Main');
        } else {
            navigation.replace('Login');
        }
    };

    const animatedStyle = useAnimatedStyle(() => {
        return {
            opacity: opacity.value,
            transform: [{ scale: scale.value }],
        };
    });

    return (
        <View style={styles.container}>
            <Animated.View style={[styles.logoContainer, animatedStyle]}>
                <Text style={styles.logoText}>Bio<Text style={styles.logoAccent}>Move</Text></Text>
                <Text style={styles.subText}>Intelligent Neural Control</Text>
            </Animated.View>
        </View>
    );
}

const styles = StyleSheet.create({
    container: {
        flex: 1,
        backgroundColor: theme.background,
        justifyContent: 'center',
        alignItems: 'center',
    },
    logoContainer: {
        alignItems: 'center',
    },
    logoText: {
        fontSize: 48,
        fontWeight: '800',
        color: theme.text,
        letterSpacing: 2,
    },
    logoAccent: {
        color: theme.accentDark,
    },
    subText: {
        marginTop: 10,
        fontSize: 14,
        color: theme.textMuted,
        letterSpacing: 1,
    }
});
