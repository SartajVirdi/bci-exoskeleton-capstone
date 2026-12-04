import React, { useState, useEffect, useRef } from 'react';
import {
  View,
  Text,
  StyleSheet,
  Dimensions,
  ScrollView,
} from 'react-native';
import { LineChart } from 'react-native-chart-kit';
import io from 'socket.io-client';
import Constants from 'expo-constants';
import { theme } from '../theme';

const screenWidth = Dimensions.get('window').width;
// Same host as the Expo dev server (and utils/api.js)
const hostUri = Constants.expoConfig?.hostUri;
const host = hostUri ? hostUri.split(':')[0] : 'localhost';
const FLASK_URL = `http://${host}:5001`;
const CHART_POINTS = 30;
const EMPTY = Array(CHART_POINTS).fill(0);

let _socket = null;
function getSocket() {
  if (!_socket || !_socket.connected) {
    _socket = io(FLASK_URL, { transports: ['websocket'], reconnection: true });
  }
  return _socket;
}

// ── Mini waveform chart ──────────────────────────────────────────────────────
function SignalChart({ data, gradientFrom, gradientTo, lineColor, label, connected, hz }) {
  const safe = data.length >= CHART_POINTS
    ? data.slice(-CHART_POINTS)
    : [...EMPTY.slice(0, CHART_POINTS - data.length), ...data];

  const chartData = safe.map((v, i) => (i === 0 && v === safe[1] ? v + 0.0001 : v));

  return (
    <View style={styles.chartCard}>
      {/* Card header */}
      <View style={styles.chartHeaderRow}>
        <View style={styles.chartLabelRow}>
          <View style={[styles.signalDot, { backgroundColor: connected ? theme.success : theme.danger }]} />
          <Text style={styles.chartTitle}>{label}</Text>
        </View>
        <View style={styles.hzBadge}>
          <Text style={styles.hzText}>{hz} Hz</Text>
        </View>
      </View>

      {!connected && (
        <Text style={styles.awaitingText}>Awaiting signal from headset…</Text>
      )}

      <LineChart
        data={{ labels: [], datasets: [{ data: chartData }] }}
        width={screenWidth - 80}
        height={140}
        withDots={false}
        withInnerLines={true}
        withOuterLines={false}
        withVerticalLabels={false}
        withHorizontalLabels={true}
        chartConfig={{
          backgroundColor: gradientFrom,
          backgroundGradientFrom: gradientFrom,
          backgroundGradientTo: gradientTo,
          decimalPlaces: 2,
          color: lineColor,
          labelColor: () => 'rgba(255,255,255,0.6)',
          strokeWidth: 2,
          propsForBackgroundLines: {
            stroke: 'rgba(255,255,255,0.1)',
            strokeDasharray: '',
          },
        }}
        bezier
        style={styles.chart}
      />
    </View>
  );
}

// ── Main Dashboard ──────────────────────────────────────────────────────────
export default function DashboardScreen() {
  const sock = getSocket();

  const [sockStatus, setSockStatus] = useState(
    sock.connected ? 'connected' : 'connecting'
  );
  const [loadedModels, setLoadedModels] = useState([]);

  // EOG
  const [eogData, setEogData] = useState([...EMPTY]);
  const [eogConnected, setEogConnected] = useState(false);
  const [eogHz, setEogHz] = useState(0);
  const eogCountRef = useRef(0);

  // EMG
  const [emgData, setEmgData] = useState([...EMPTY]);
  const [emgConnected, setEmgConnected] = useState(false);
  const [emgHz, setEmgHz] = useState(0);
  const emgCountRef = useRef(0);

  // Hz counter every second
  useEffect(() => {
    const t = setInterval(() => {
      setEogHz(eogCountRef.current);
      setEmgHz(emgCountRef.current);
      eogCountRef.current = 0;
      emgCountRef.current = 0;
    }, 1000);
    return () => clearInterval(t);
  }, []);

  // Socket events
  useEffect(() => {
    const s = sock;

    const onConnect = () => setSockStatus('connected');
    const onDisconnect = () => {
      setSockStatus('disconnected');
      setEogConnected(false);
      setEmgConnected(false);
    };
    const onStatus = (msg) => {
      if (msg.loaded_models) setLoadedModels(msg.loaded_models);
    };
    const onEog = (inc) => {
      const v = typeof inc.value === 'number' ? inc.value : inc.value[0];
      setEogConnected(true);
      eogCountRef.current += 1;
      setEogData((prev) => {
        const next = [...prev, v];
        return next.length > CHART_POINTS ? next.slice(-CHART_POINTS) : next;
      });
    };
    const onEmg = (inc) => {
      const arr = Array.isArray(inc.value) ? inc.value : [inc.value];
      const mean = arr.reduce((a, b) => a + b, 0) / arr.length;
      setEmgConnected(true);
      emgCountRef.current += 1;
      setEmgData((prev) => {
        const next = [...prev, mean];
        return next.length > CHART_POINTS ? next.slice(-CHART_POINTS) : next;
      });
    };

    s.on('connect', onConnect);
    s.on('disconnect', onDisconnect);
    s.on('status', onStatus);
    s.on('live_eog_data', onEog);
    s.on('live_emg_data', onEmg);
    if (s.connected) setSockStatus('connected');

    return () => {
      s.off('connect', onConnect);
      s.off('disconnect', onDisconnect);
      s.off('status', onStatus);
      s.off('live_eog_data', onEog);
      s.off('live_emg_data', onEmg);
    };
  }, []);

  const statusColor =
    sockStatus === 'connected' ? theme.success :
    sockStatus === 'connecting' ? theme.warning : theme.danger;
  const statusLabel =
    sockStatus === 'connected' ? 'Connected' :
    sockStatus === 'connecting' ? 'Connecting…' : 'Disconnected';

  return (
    <ScrollView
      style={styles.container}
      contentContainerStyle={styles.content}
    >
      {/* ── Page Title ── */}
      <Text style={styles.pageTitle}>Live Dashboard</Text>
      <Text style={styles.pageSubtitle}>Real-time BCI signal stream</Text>

      {/* ── Analytics header card (matches Session Analytics style) ── */}
      <View style={styles.analyticsCard}>
        <Text style={styles.analyticsTitle}>Signal Overview</Text>
        <View style={styles.statGrid}>
          <View style={styles.statBox}>
            <View style={[styles.statusDot, { backgroundColor: statusColor }]} />
            <Text style={styles.statValue}>{statusLabel}</Text>
            <Text style={styles.statLabel}>Server</Text>
          </View>
          <View style={styles.statBox}>
            <View style={[styles.statusDot, { backgroundColor: eogConnected ? theme.success : theme.danger }]} />
            <Text style={styles.statValue}>{eogHz} Hz</Text>
            <Text style={styles.statLabel}>EOG</Text>
          </View>
          <View style={styles.statBox}>
            <View style={[styles.statusDot, { backgroundColor: emgConnected ? theme.success : theme.danger }]} />
            <Text style={styles.statValue}>{emgHz} Hz</Text>
            <Text style={styles.statLabel}>EMG</Text>
          </View>
          <View style={styles.statBox}>
            <Text style={styles.statValue}>{loadedModels.length}</Text>
            <Text style={styles.statLabel}>Models</Text>
          </View>
        </View>
      </View>

      {/* ── EOG Chart ── */}
      <SignalChart
        data={eogData}
        gradientFrom={theme.accentDark}
        gradientTo="#9F97E8"
        lineColor={(opacity = 1) => `rgba(255,255,255,${opacity})`}
        label="EOG — Eye Movement"
        connected={eogConnected}
        hz={eogHz}
      />

      {!eogConnected && sockStatus === 'connected' && (
        <View style={styles.hintCard}>
          <Text style={styles.hintText}>
            🔌  Connect headset → emit{' '}
            <Text style={styles.hintCode}>stream_eog {'{ value: [ch1, ch2] }'}</Text>
            {' '}to Flask
          </Text>
        </View>
      )}

      {/* ── EMG Chart ── */}
      <SignalChart
        data={emgData}
        gradientFrom="#2ecc71"
        gradientTo="#27ae60"
        lineColor={(opacity = 1) => `rgba(255,255,255,${opacity})`}
        label="EMG — Muscle Activity (7 ch mean)"
        connected={emgConnected}
        hz={emgHz}
      />

      {!emgConnected && sockStatus === 'connected' && (
        <View style={styles.hintCard}>
          <Text style={styles.hintText}>
            🦾  Connect headset → emit{' '}
            <Text style={styles.hintCode}>stream_emg {'{ value: [ch1…ch7] }'}</Text>
            {' '}to Flask
          </Text>
        </View>
      )}

      {/* ── Loaded model pills ── */}
      {loadedModels.length > 0 && (
        <View style={styles.modelsCard}>
          <Text style={styles.modelsTitle}>✅ Models ready on server</Text>
          <View style={styles.pillWrap}>
            {loadedModels.map((m) => (
              <View key={m} style={styles.modelPill}>
                <Text style={styles.modelPillText}>{m}</Text>
              </View>
            ))}
          </View>
        </View>
      )}

      <View style={{ height: 40 }} />
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: theme.backgroundLight },
  content: { paddingHorizontal: 20, paddingTop: 50, paddingBottom: 20 },

  pageTitle: { fontSize: 24, fontWeight: '700', color: theme.textDark, marginBottom: 4 },
  pageSubtitle: { fontSize: 13, color: theme.textMuted, marginBottom: 20 },

  // Analytics card — matches HistoryScreen style
  analyticsCard: {
    backgroundColor: theme.accentDark,
    borderRadius: 16,
    padding: 20,
    marginBottom: 18,
  },
  analyticsTitle: {
    color: '#fff',
    fontSize: 15,
    fontWeight: '600',
    marginBottom: 14,
    opacity: 0.9,
  },
  statGrid: {
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  statBox: {
    flex: 1,
    backgroundColor: 'rgba(255,255,255,0.15)',
    borderRadius: 12,
    padding: 10,
    marginHorizontal: 4,
    alignItems: 'center',
  },
  statusDot: {
    width: 8,
    height: 8,
    borderRadius: 4,
    marginBottom: 5,
  },
  statValue: {
    color: '#fff',
    fontSize: 13,
    fontWeight: '800',
    textAlign: 'center',
    marginBottom: 3,
  },
  statLabel: {
    color: '#fff',
    fontSize: 10,
    opacity: 0.75,
    textTransform: 'uppercase',
    letterSpacing: 0.8,
    textAlign: 'center',
  },

  // Signal chart card — white card like historyCard
  chartCard: {
    backgroundColor: '#fff',
    borderRadius: 16,
    padding: 16,
    marginBottom: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.05,
    shadowRadius: 5,
    elevation: 2,
  },
  chartHeaderRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 10,
  },
  chartLabelRow: { flexDirection: 'row', alignItems: 'center' },
  signalDot: { width: 8, height: 8, borderRadius: 4, marginRight: 8 },
  chartTitle: { fontSize: 14, fontWeight: '700', color: theme.textDark },
  hzBadge: {
    backgroundColor: theme.accent,
    borderRadius: 8,
    paddingHorizontal: 10,
    paddingVertical: 4,
  },
  hzText: { color: theme.accentDark, fontSize: 12, fontWeight: '700' },
  awaitingText: {
    fontSize: 12,
    color: theme.warning,
    fontStyle: 'italic',
    marginBottom: 6,
  },
  chart: { borderRadius: 12, marginHorizontal: -4 },

  // Hint cards below chart when no signal
  hintCard: {
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 12,
    marginBottom: 14,
    borderLeftWidth: 3,
    borderLeftColor: theme.accentDark,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.04,
    shadowRadius: 4,
    elevation: 1,
  },
  hintText: { fontSize: 12, color: theme.textMuted, lineHeight: 18 },
  hintCode: { color: theme.accentDark, fontFamily: 'Courier', fontWeight: '600' },

  // Models card
  modelsCard: {
    backgroundColor: '#fff',
    borderRadius: 16,
    padding: 16,
    marginTop: 4,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.05,
    shadowRadius: 5,
    elevation: 2,
  },
  modelsTitle: { fontSize: 13, fontWeight: '700', color: theme.success, marginBottom: 10 },
  pillWrap: { flexDirection: 'row', flexWrap: 'wrap', gap: 8 },
  modelPill: {
    backgroundColor: theme.accent,
    borderRadius: 8,
    paddingHorizontal: 10,
    paddingVertical: 5,
  },
  modelPillText: { color: theme.accentDark, fontSize: 11, fontWeight: '700' },
});