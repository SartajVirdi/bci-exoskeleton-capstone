import React, { useState, useEffect, useRef, useCallback } from 'react';
import { useFocusEffect } from '@react-navigation/native';
import {
  View, Text, TouchableOpacity, ScrollView,
  StyleSheet, ActivityIndicator,
} from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { theme } from '../theme';
import api from '../utils/api';
import io from 'socket.io-client';
import Constants from 'expo-constants';

// ─── Socket ─────────────────────────────────────────────────────────────────
// Same host as the Expo dev server (and utils/api.js), so a phone on the LAN
// reaches the Flask server on this machine.
const hostUri = Constants.expoConfig?.hostUri;
const host = hostUri ? hostUri.split(':')[0] : 'localhost';
const FLASK_URL = `http://${host}:5001`;
let _socket = null;
function getSocket() {
  if (!_socket || !_socket.connected) {
    _socket = io(FLASK_URL, { transports: ['websocket'], reconnection: true });
  }
  return _socket;
}

// fusion-service (5-branch replay of held-out test windows) on port 5002.
// Created once; socket.io handles reconnection itself.
const FUSION_URL = `http://${host}:5002`;
let _fusionSocket = null;
function getFusionSocket() {
  if (!_fusionSocket) {
    _fusionSocket = io(FUSION_URL, { transports: ['websocket'], reconnection: true });
  }
  return _fusionSocket;
}

// ─── Fusion task options (class names as sent by fusion-service) ─────────────
const FUSION_TASKS = [
  { key: 'multigrasp', label: 'Multi-Grasp', classes: ['Cylindrical', 'Spherical', 'Lumbrical', 'Rest'] },
  { key: 'twist',      label: 'Wrist Twist', classes: ['Left', 'Right', 'Rest'] },
  { key: 'reaching',   label: 'Reaching',    classes: ['Forward', 'Backward', 'Left', 'Right', 'Up', 'Down', 'Rest'] },
];
const FUSION_PARADIGMS = [
  { key: 'realMove', label: 'Real Move' },
  { key: 'MI',       label: 'Motor Imagery' },
];

// ─── EMG model options ───────────────────────────────────────────────────────
const EMG_TASKS = [
  { key: 'multigrasp', label: 'Multi-Grasp',  classes: ['rest', 'lateral', 'tip', 'tripod'] },
  { key: 'twist',      label: 'Wrist Twist',   classes: ['rest', 'pronation', 'supination'] },
  { key: 'reaching',   label: 'Reaching',      classes: ['rest', 'forward', 'backward', 'left', 'right', 'up', 'down'] },
];
// Paradigms removed: only realMove is used.

// ─── EOG class map ───────────────────────────────────────────────────────────
const EOG_CLASS_MAP = ['GRIP', 'LIFT', 'LEFT', 'RIGHT', 'RELEASE', 'REST', 'UNKNOWN'];

const MOVEMENT_ICONS = {
  GRIP: '✊', LIFT: '☝️', LEFT: '👈', RIGHT: '👉',
  RELEASE: '🖐️', REST: '🧘', UNKNOWN: '❓',
  rest: '🧘', lateral: '🤙', tip: '☝️', tripod: '🤞',
  pronation: '🔄', supination: '🔃',
  forward: '⬆️', backward: '⬇️', up: '🆙', down: '🔽',
  // fusion-service class names
  Left: '👈', Right: '👉', Rest: '🧘',
  Cylindrical: '✊', Spherical: '🤲', Lumbrical: '🤏',
  Forward: '⬆️', Backward: '⬇️', Up: '🆙', Down: '🔽',
};

function confidenceColor(c) {
  if (c >= 0.85) return theme.success;
  if (c >= 0.60) return theme.warning;
  return theme.danger;
}

// ─── Small chip button ───────────────────────────────────────────────────────
function Chip({ label, active, onPress }) {
  return (
    <TouchableOpacity
      style={[styles.chip, active && styles.chipActive]}
      onPress={onPress}
    >
      <Text style={[styles.chipText, active && styles.chipTextActive]}>{label}</Text>
    </TouchableOpacity>
  );
}

// ─── Main Screen ─────────────────────────────────────────────────────────────
export default function PredictionScreen({ navigation }) {
  const [threshold, setThreshold] = useState(80);
  const [mode, setMode] = useState('emg');           // 'emg' | 'eog' | 'fusion'
  const [emgTask, setEmgTask] = useState('multigrasp');
  const [fusionTask, setFusionTask] = useState('twist');
  const [fusionParadigm, setFusionParadigm] = useState('realMove');

  const sock = mode === 'fusion' ? getFusionSocket() : getSocket();

  const [streaming, setStreaming] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const [sockConnected, setSockConnected] = useState(sock.connected);
  const [headsetConnected, setHeadsetConnected] = useState(false);

  const sampleCountRef = useRef(0);
  const analyzeTimeoutRef = useRef(null);   // pending "no prediction received" timer
  const [sampleHz, setSampleHz] = useState(0);

  // Hz counter
  useEffect(() => {
    const t = setInterval(() => {
      setSampleHz(sampleCountRef.current);
      sampleCountRef.current = 0;
    }, 1000);
    return () => clearInterval(t);
  }, []);

  // Load saved threshold every time the screen comes into focus, so a change
  // made in Settings applies without reloading the app
  useFocusEffect(
    useCallback(() => {
      AsyncStorage.getItem('confidenceThreshold').then((t) => {
        if (t) setThreshold(parseInt(t));
      });
    }, [])
  );

  // Socket events
  useEffect(() => {
    const s = sock;
    setSockConnected(s.connected);   // the socket changes with the mode
    setHeadsetConnected(false);

    const onConnect    = () => setSockConnected(true);
    const onDisconnect = () => { setSockConnected(false); setHeadsetConnected(false); setStreaming(false); };

    const onEog = () => { sampleCountRef.current += 1; if (mode === 'eog') setHeadsetConnected(true); };
    const onEmg = () => { sampleCountRef.current += 1; if (mode === 'emg') setHeadsetConnected(true); };
    const onFusionLive = () => { sampleCountRef.current += 1; if (mode === 'fusion') setHeadsetConnected(true); };

    const onPrediction = async (data) => {
      if (data.stream !== mode) return;
      clearTimeout(analyzeTimeoutRef.current);
      analyzeTimeoutRef.current = null;
      setStreaming(false);

      const predLabel = mode === 'eog'
        ? (EOG_CLASS_MAP[data.class] || 'UNKNOWN')
        : (data.label || 'UNKNOWN');

      const predData = {
        prediction:  predLabel,
        confidence:  data.confidence,
        top_classes: data.top_classes || [],
        latency_ms:  data.latency_ms,
        model:       data.model,
        stream:      data.stream,
      };

      try {
        const res = await api.post('/history', {
          predictedAction: predLabel,
          confidenceScore: data.confidence,
          inferenceTimeMs: data.latency_ms,
        });
        predData.historyId = res.data._id;
      } catch (e) {
        console.log('History save failed:', e.message);
      }

      setResult(predData);
    };

    const onError = (err) => {
      setError(err.msg || 'Server error');
      setStreaming(false);
    };

    s.on('connect', onConnect);
    s.on('disconnect', onDisconnect);
    s.on('live_eog_data', onEog);
    s.on('live_emg_data', onEmg);
    s.on('live_fusion_data', onFusionLive);
    s.on('prediction_result', onPrediction);
    s.on('error', onError);

    return () => {
      // Runs on mode change and on unmount: drop any pending analyze timeout
      clearTimeout(analyzeTimeoutRef.current);
      analyzeTimeoutRef.current = null;
      s.off('connect', onConnect);
      s.off('disconnect', onDisconnect);
      s.off('live_eog_data', onEog);
      s.off('live_emg_data', onEmg);
      s.off('live_fusion_data', onFusionLive);
      s.off('prediction_result', onPrediction);
      s.off('error', onError);
    };
  }, [mode]);

  // Sync EMG model on server when selection changes
  useEffect(() => {
    if (mode === 'emg' && sock.connected) {
      sock.emit('set_emg_model', { task: emgTask, paradigm: 'realMove' });
    }
  }, [emgTask, mode]);

  // Start (or restart) the fusion replay when the selection changes, and
  // again whenever the fusion socket (re)connects.
  useEffect(() => {
    if (mode !== 'fusion') return;
    const s = getFusionSocket();
    const sync = () => s.emit('set_fusion_model', { task: fusionTask, paradigm: fusionParadigm });
    if (s.connected) sync();
    s.on('connect', sync);
    return () => {
      s.off('connect', sync);
      s.emit('stop_replay');
    };
  }, [fusionTask, fusionParadigm, mode]);

  // ── Analyze ───────────────────────────────────────────────────────────────
  const handleAnalyze = () => {
    if (!sockConnected) {
      setError(mode === 'fusion' ? 'Not connected to fusion-service (port 5002).' : 'Not connected to Flask server.');
      return;
    }
    if (!headsetConnected) {
      setError(
        mode === 'emg'
          ? "No EMG signal detected. Ensure headset is streaming stream_emg to Flask."
          : mode === 'eog'
            ? "No EOG signal detected. Ensure headset is streaming stream_eog to Flask."
            : "No fusion replay data yet. Wait for the first replayed window from fusion-service."
      );
      return;
    }

    setResult(null);
    setError(null);
    setStreaming(true);

    if (mode === 'emg') {
      sock.emit('set_emg_model', { task: emgTask, paradigm: 'realMove' });
    } else if (mode === 'fusion') {
      sock.emit('analyze_fusion');   // scores the window currently being replayed
    }

    // Real data is already streaming from headset → server will emit prediction_result
    clearTimeout(analyzeTimeoutRef.current);
    analyzeTimeoutRef.current = setTimeout(() => {
      analyzeTimeoutRef.current = null;
      setStreaming(false);
      setError('Timeout: no prediction received. Is the headset actively streaming?');
    }, 20000);
  };

  const currentTask = EMG_TASKS.find((t) => t.key === emgTask);
  const currentFusionTask = FUSION_TASKS.find((t) => t.key === fusionTask);
  const fusionClasses = currentFusionTask
    ? currentFusionTask.classes.filter((c) => !(fusionTask === 'reaching' && fusionParadigm === 'MI' && c === 'Rest'))
    : [];
  const connColor = !sockConnected ? theme.danger : headsetConnected ? theme.success : theme.warning;
  const connLabel = !sockConnected ? 'No server' : headsetConnected ? `${sampleHz} Hz` : 'No signal';

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>

      {/* ── Title + status ── */}
      <Text style={styles.pageTitle}>Movement Prediction</Text>
      <Text style={styles.pageSubtitle}>
        {mode === 'fusion'
          ? 'Replay of held-out test recordings (offline pipeline)'
          : 'Live BCI inference — no simulation'}
      </Text>

      {/* ── Signal / connection overview (analytics-style purple card) ── */}
      <View style={styles.analyticsCard}>
        <Text style={styles.analyticsTitle}>Signal Status</Text>
        <View style={styles.statGrid}>
          <View style={styles.statBox}>
            <View style={[styles.statusDot, { backgroundColor: sockConnected ? theme.success : theme.danger }]} />
            <Text style={styles.statValue}>{sockConnected ? 'Online' : 'Offline'}</Text>
            <Text style={styles.statLabel}>Server</Text>
          </View>
          <View style={styles.statBox}>
            <View style={[styles.statusDot, { backgroundColor: connColor }]} />
            <Text style={styles.statValue}>{connLabel}</Text>
            <Text style={styles.statLabel}>Headset</Text>
          </View>
          <View style={styles.statBox}>
            <Text style={styles.statValue}>{mode.toUpperCase()}</Text>
            <Text style={styles.statLabel}>Mode</Text>
          </View>
          <View style={styles.statBox}>
            <Text style={styles.statValue}>{threshold}%</Text>
            <Text style={styles.statLabel}>Threshold</Text>
          </View>
        </View>
      </View>

      {/* ── Mode toggle ── */}
      <View style={styles.sectionCard}>
        <Text style={styles.sectionTitle}>Signal Mode</Text>
        <View style={styles.modeRow}>
          <Chip
            label="🦾  EMG"
            active={mode === 'emg'}
            onPress={() => { setMode('emg'); setResult(null); setError(null); }}
          />
          <Chip
            label="👁  EOG"
            active={mode === 'eog'}
            onPress={() => { setMode('eog'); setResult(null); setError(null); }}
          />
          <Chip
            label="🧠  Fusion"
            active={mode === 'fusion'}
            onPress={() => { setMode('fusion'); setResult(null); setError(null); }}
          />
        </View>
      </View>

      {/* ── Fusion task + paradigm selector ── */}
      {mode === 'fusion' && (
        <View style={styles.sectionCard}>
          <Text style={styles.sectionTitle}>Fusion Replay (EEG + EMG + EOG)</Text>
          <Text style={styles.pickerLabel}>Task</Text>
          <View style={styles.chipRow}>
            {FUSION_TASKS.map((t) => (
              <Chip
                key={t.key}
                label={t.label}
                active={fusionTask === t.key}
                onPress={() => { setFusionTask(t.key); setResult(null); setError(null); }}
              />
            ))}
          </View>
          <Text style={styles.pickerLabel}>Paradigm</Text>
          <View style={styles.chipRow}>
            {FUSION_PARADIGMS.map((p) => (
              <Chip
                key={p.key}
                label={p.label}
                active={fusionParadigm === p.key}
                onPress={() => { setFusionParadigm(p.key); setResult(null); setError(null); }}
              />
            ))}
          </View>
          <Text style={styles.classHint}>
            Classes: {fusionClasses.join(' · ')}
          </Text>
        </View>
      )}

      {/* ── EMG model selector ── */}
      {mode === 'emg' && (
        <View style={styles.sectionCard}>
          <Text style={styles.sectionTitle}>EMG Model</Text>

          <Text style={styles.pickerLabel}>Task</Text>
          <View style={styles.chipRow}>
            {EMG_TASKS.map((t) => (
              <Chip
                key={t.key}
                label={t.label}
                active={emgTask === t.key}
                onPress={() => setEmgTask(t.key)}
              />
            ))}
          </View>



          {currentTask && (
            <Text style={styles.classHint}>
              Classes: {currentTask.classes.join(' · ')}
            </Text>
          )}
        </View>
      )}

      {/* ── Headset not streaming warning ── */}
      {sockConnected && !headsetConnected && (
        <View style={styles.warnCard}>
          <Text style={styles.warnTitle}>⚠️  No headset signal detected</Text>
          <Text style={styles.warnBody}>
            {mode === 'emg'
              ? "Ensure your BCI device is streaming to Flask:\nsocket.emit('stream_emg', { value: [ch1..ch7] })"
              : mode === 'eog'
                ? "Ensure your BCI device is streaming to Flask:\nsocket.emit('stream_eog', { value: [ch1, ch2] })"
                : "Waiting for fusion-service (port 5002) to replay the first test window.\nStart it with: cd fusion-service && venv/bin/python app.py"}
          </Text>
        </View>
      )}

      {/* ── Error ── */}
      {error && (
        <View style={styles.errorCard}>
          <Text style={styles.errorText}>❌  {error}</Text>
        </View>
      )}

      {/* ── Result box ── */}
      <View style={styles.resultBox}>
        {streaming && (
          <View style={styles.loadingRow}>
            <ActivityIndicator size="large" color={theme.accentDark} />
            <Text style={styles.loadingText}>Waiting for prediction…</Text>
          </View>
        )}

        {!streaming && !result && (
          <Text style={styles.placeholder}>
            {!headsetConnected
              ? 'Connect headset to enable prediction'
              : 'Tap Analyze to predict movement'}
          </Text>
        )}

        {!streaming && result?.prediction && (
          <View style={{ width: '100%' }}>
            {/* Icon + label */}
            <View style={styles.mainResult}>
              <Text style={styles.resultIcon}>
                {MOVEMENT_ICONS[result.prediction] ?? '🤖'}
              </Text>
              <View style={{ marginLeft: 15 }}>
                <Text style={styles.actionLabel}>Detected Action</Text>
                <Text style={styles.movementText}>{result.prediction.toUpperCase()}</Text>
                {result.model && (
                  <Text style={styles.modelTag}>{result.model}</Text>
                )}
              </View>
            </View>

            {/* Confidence bar */}
            <Text style={styles.confLabel}>
              Confidence: {Math.round(result.confidence * 100)}%
            </Text>
            <View style={styles.barBg}>
              <View
                style={[
                  styles.barFill,
                  {
                    width: `${result.confidence * 100}%`,
                    backgroundColor: confidenceColor(result.confidence),
                  },
                ]}
              />
            </View>

            {/* Top predictions */}
            {result.top_classes.length > 0 && (
              <View style={styles.topBox}>
                <Text style={styles.topBoxTitle}>Top Predictions</Text>
                {result.top_classes.slice(0, 4).map((tc, i) => (
                  <View key={i} style={styles.topRow}>
                    <Text style={styles.topName}>
                      {tc.label || EOG_CLASS_MAP[tc.class_idx] || `Class ${tc.class_idx}`}
                    </Text>
                    <Text style={styles.topPct}>{Math.round(tc.prob * 100)}%</Text>
                  </View>
                ))}

                <View style={styles.divider} />

                {result.latency_ms != null && (
                  <Text style={styles.latencyText}>
                    ⚡ Inference: {result.latency_ms} ms
                  </Text>
                )}
              </View>
            )}

            {/* Threshold verdict */}
            <Text style={[styles.thresholdStatus, { color: confidenceColor(result.confidence) }]}>
              {result.confidence * 100 >= threshold
                ? '✅ High confidence — safe to execute'
                : `❌ Below ${threshold}% threshold — re-analyze`}
            </Text>
          </View>
        )}
      </View>

      {/* ── Buttons ── */}
      <TouchableOpacity
        style={[styles.analyzeBtn, (streaming || !sockConnected) && { opacity: 0.5 }]}
        onPress={handleAnalyze}
        disabled={streaming || !sockConnected}
      >
        {streaming
          ? <ActivityIndicator color="#fff" />
          : <Text style={styles.analyzeBtnText}>🔍 Analyze</Text>
        }
      </TouchableOpacity>

      {result?.prediction && !streaming && result.confidence * 100 >= threshold && (
        <TouchableOpacity
          style={styles.executeBtn}
          onPress={() =>
            navigation.navigate('Execution', {
              action: result.prediction,
              historyId: result.historyId,
            })
          }
        >
          <Text style={styles.executeBtnText}>
            Execute {result.prediction.toUpperCase()} →
          </Text>
        </TouchableOpacity>
      )}

      <View style={{ height: 40 }} />
    </ScrollView>
  );
}

// ─── Styles — matching old app theme exactly ──────────────────────────────────
const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: theme.backgroundLight },
  content: { padding: 20, paddingTop: 50 },

  pageTitle: { fontSize: 24, fontWeight: '700', color: theme.textDark, marginBottom: 4 },
  pageSubtitle: { fontSize: 13, color: theme.textMuted, marginBottom: 20 },

  // Purple analytics-style banner (same as HistoryScreen)
  analyticsCard: {
    backgroundColor: theme.accentDark,
    borderRadius: 16,
    padding: 20,
    marginBottom: 16,
  },
  analyticsTitle: {
    color: '#fff',
    fontSize: 15,
    fontWeight: '600',
    marginBottom: 14,
    opacity: 0.9,
  },
  statGrid: { flexDirection: 'row', justifyContent: 'space-between' },
  statBox: {
    flex: 1,
    backgroundColor: 'rgba(255,255,255,0.15)',
    borderRadius: 12,
    padding: 10,
    marginHorizontal: 4,
    alignItems: 'center',
  },
  statusDot: { width: 8, height: 8, borderRadius: 4, marginBottom: 5 },
  statValue: { color: '#fff', fontSize: 13, fontWeight: '800', textAlign: 'center', marginBottom: 3 },
  statLabel: { color: '#fff', fontSize: 10, opacity: 0.75, textTransform: 'uppercase', letterSpacing: 0.8, textAlign: 'center' },

  // White section cards (same as ProfileScreen settingsGroup)
  sectionCard: {
    backgroundColor: '#fff',
    borderRadius: 16,
    padding: 16,
    marginBottom: 14,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.05,
    shadowRadius: 5,
    elevation: 2,
  },
  sectionTitle: {
    fontSize: 13,
    fontWeight: '700',
    color: theme.textDark,
    textTransform: 'uppercase',
    letterSpacing: 1,
    marginBottom: 12,
  },
  modeRow: { flexDirection: 'row', gap: 10 },

  // Chip buttons
  chip: {
    paddingHorizontal: 14,
    paddingVertical: 9,
    borderRadius: 10,
    backgroundColor: theme.backgroundLight,
    borderWidth: 1,
    borderColor: theme.borderLight,
    marginRight: 8,
    marginBottom: 8,
  },
  chipActive: {
    backgroundColor: theme.accent,
    borderColor: theme.accentDark,
  },
  chipText: { color: theme.textMuted, fontWeight: '600', fontSize: 13 },
  chipTextActive: { color: theme.accentDark },
  chipRow: { flexDirection: 'row', flexWrap: 'wrap' },

  pickerLabel: {
    fontSize: 11,
    fontWeight: '600',
    color: theme.textMuted,
    textTransform: 'uppercase',
    letterSpacing: 1,
    marginBottom: 8,
  },
  classHint: {
    marginTop: 10,
    color: theme.textMuted,
    fontSize: 12,
    fontStyle: 'italic',
  },

  // Warning card
  warnCard: {
    backgroundColor: '#FFFBEB',
    borderRadius: 14,
    padding: 14,
    marginBottom: 14,
    borderLeftWidth: 3,
    borderLeftColor: theme.warning,
  },
  warnTitle: { color: '#92400E', fontWeight: '700', marginBottom: 6 },
  warnBody: { color: '#78350F', fontSize: 12, lineHeight: 18 },

  // Error card
  errorCard: {
    backgroundColor: '#FEF2F2',
    borderRadius: 12,
    padding: 14,
    marginBottom: 14,
    borderLeftWidth: 3,
    borderLeftColor: theme.danger,
  },
  errorText: { color: theme.danger, fontWeight: '600', fontSize: 13 },

  // Result box — white card like historyCard
  resultBox: {
    backgroundColor: '#fff',
    borderRadius: 16,
    padding: 24,
    alignItems: 'center',
    minHeight: 200,
    justifyContent: 'center',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.05,
    shadowRadius: 5,
    elevation: 2,
    marginBottom: 20,
    width: '100%',
  },
  loadingRow: { alignItems: 'center' },
  loadingText: { color: theme.textMuted, marginTop: 12, fontSize: 14 },
  placeholder: { color: theme.textMuted, fontSize: 15, textAlign: 'center' },

  mainResult: { flexDirection: 'row', alignItems: 'center', marginBottom: 20 },
  resultIcon: { fontSize: 56 },
  actionLabel: { color: theme.textMuted, fontSize: 11, fontWeight: '600', textTransform: 'uppercase', letterSpacing: 1 },
  movementText: { fontSize: 30, fontWeight: '800', color: theme.textDark, marginTop: 2 },
  modelTag: { color: theme.accentDark, fontSize: 11, marginTop: 4, fontWeight: '600' },

  confLabel: { color: theme.textMuted, fontSize: 13, marginBottom: 8, alignSelf: 'flex-start' },
  barBg: {
    width: '100%', height: 10,
    backgroundColor: theme.borderLight,
    borderRadius: 5, overflow: 'hidden', marginBottom: 16,
  },
  barFill: { height: '100%', borderRadius: 5 },

  topBox: {
    backgroundColor: theme.backgroundLight,
    borderRadius: 12,
    padding: 14,
    marginBottom: 12,
    width: '100%',
  },
  topBoxTitle: {
    fontSize: 11,
    fontWeight: '700',
    color: theme.textMuted,
    textTransform: 'uppercase',
    letterSpacing: 1,
    marginBottom: 10,
  },
  topRow: { flexDirection: 'row', justifyContent: 'space-between', marginBottom: 6 },
  topName: { color: theme.textDark, fontSize: 14, fontWeight: '600' },
  topPct: { color: theme.textMuted, fontSize: 14, fontWeight: '700' },
  divider: { height: 1, backgroundColor: theme.borderLight, marginVertical: 10 },
  latencyText: {
    color: theme.textMuted,
    fontSize: 11,
    fontStyle: 'italic',
    textAlign: 'right',
  },
  thresholdStatus: {
    fontSize: 13,
    fontWeight: '600',
    textAlign: 'center',
    marginTop: 4,
    width: '100%',
  },

  // Buttons — same style as old analyze / execute
  analyzeBtn: {
    backgroundColor: theme.accentDark,
    borderRadius: 12,
    padding: 18,
    alignItems: 'center',
    marginBottom: 12,
  },
  analyzeBtnText: { color: '#fff', fontSize: 16, fontWeight: '700' },

  executeBtn: {
    backgroundColor: theme.success,
    borderRadius: 12,
    padding: 18,
    alignItems: 'center',
    marginBottom: 12,
  },
  executeBtnText: { color: '#fff', fontSize: 16, fontWeight: '700' },
});