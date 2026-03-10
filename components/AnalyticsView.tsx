import React, { useMemo } from 'react';
import { SensorData, Status } from '@/types';

interface AnalyticsViewProps {
  status: Status;
  sensorData: SensorData;
  predictedHistory: number[];
}

const MAX_LEVEL_FOR_CHART = 4;

// ─── Shared risk helpers ──────────────────────────────────────────────────────

const getRiskColor = (score: number): string => {
  if (score < 0.4) return 'text-green-400';
  if (score <= 0.7) return 'text-orange-400';
  return 'text-red-500';
};

const getRiskLabel = (score: number): string => {
  if (score < 0.4) return 'LOW';
  if (score <= 0.7) return 'MEDIUM';
  return 'HIGH';
};

const getRiskBarColor = (score: number): string => {
  if (score < 0.4) return 'bg-green-500';
  if (score <= 0.7) return 'bg-orange-400';
  return 'bg-red-500';
};

// ─── Amplification colour ─────────────────────────────────────────────────────
const getAmplificationColor = (amp: number): string => {
  if (amp > 0.01) return 'text-green-400';
  if (amp < -0.01) return 'text-red-400';
  return 'text-gray-400';
};

const getAmplificationLabel = (amp: number): string => {
  if (amp > 0.01) return '▲ Quantum amplifying risk';
  if (amp < -0.01) return '▼ Quantum dampening risk';
  return '● Quantum neutral';
};

// ─── Reusable ring gauge ──────────────────────────────────────────────────────

interface RingGaugeProps {
  /** Value in [0, 1]. */
  value: number;
  label: string;
  accentColor: string;
}

const RingGauge: React.FC<RingGaugeProps> = ({ value, label, accentColor }) => {
  const clamped = Math.max(0, Math.min(1, value));
  const circumference = 2 * Math.PI * 40;
  const offset = circumference * (1 - clamped);

  return (
    <div className="flex flex-col items-center">
      <div className="relative w-32 h-32">
        <svg className="w-full h-full -rotate-90" viewBox="0 0 100 100">
          <circle cx="50" cy="50" r="40" strokeWidth="10" className="text-gray-700" stroke="currentColor" fill="none" />
          <circle
            cx="50" cy="50" r="40" strokeWidth="10"
            stroke={accentColor} fill="none" strokeLinecap="round"
            strokeDasharray={circumference}
            strokeDashoffset={offset}
            style={{ transition: 'stroke-dashoffset 0.5s ease-out' }}
          />
        </svg>
        <div className="absolute inset-0 flex items-center justify-center font-mono text-2xl text-white">
          {Math.round(clamped * 100)}%
        </div>
      </div>
      <p className="mt-2 font-mono text-sm text-gray-400">{label}</p>
    </div>
  );
};

// ─── Main view ────────────────────────────────────────────────────────────────

const AnalyticsView: React.FC<AnalyticsViewProps> = ({ status, sensorData, predictedHistory }) => {
  const probabilityPercent = Math.round(sensorData.floodProbability * 100);

  const classicalColor = getRiskColor(sensorData.classicalRiskScore);
  const classicalLabel = getRiskLabel(sensorData.classicalRiskScore);
  const quantumColor   = getRiskColor(sensorData.quantumRiskScore);
  const quantumLabel   = getRiskLabel(sensorData.quantumRiskScore);
  const hybridColor    = getRiskColor(sensorData.hybridRiskScore);
  const hybridLabel    = getRiskLabel(sensorData.hybridRiskScore);

  const chartPoints = useMemo(() => {
    if (predictedHistory.length <= 1) return '0,50 100,50';
    return predictedHistory
      .map((value, index) => {
        const x = (index / (predictedHistory.length - 1)) * 100;
        const y = 100 - Math.max(0, Math.min(1, value / MAX_LEVEL_FOR_CHART)) * 100;
        return `${x},${y}`;
      })
      .join(' ');
  }, [predictedHistory]);

  const barWidth = (score: number) =>
    `${Math.min(100, Math.max(0, score * 100))}%`;

  return (
    <div className="h-full p-4 space-y-6">

      {/* ── Row 1: Flood Probability + Trend Chart ── */}
      <div>
        <h2 className="text-3xl font-bold font-mono text-cyan-400 mb-4">// PREDICTIVE ANALYTICS</h2>
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

          {/* Flood Probability ring */}
          <div className="bg-gray-900 border border-gray-700 rounded-lg p-6 flex flex-col items-center justify-center">
            <h3 className="font-mono text-lg text-green-400 mb-4">{'>'} Flood Probability</h3>
            <div className="relative w-40 h-40">
              <svg className="w-full h-full -rotate-90" viewBox="0 0 100 100">
                <circle cx="50" cy="50" r="40" strokeWidth="10" className="text-gray-700" stroke="currentColor" fill="none" />
                <circle
                  cx="50" cy="50" r="40" strokeWidth="10"
                  className="text-cyan-400" stroke="currentColor" fill="none" strokeLinecap="round"
                  strokeDasharray={`${2 * Math.PI * 40}`}
                  strokeDashoffset={`${2 * Math.PI * 40 * (1 - sensorData.floodProbability)}`}
                />
              </svg>
              <div className="absolute inset-0 flex items-center justify-center font-mono text-3xl text-white">
                {probabilityPercent}%
              </div>
            </div>
          </div>

          {/* Predicted Level Trend */}
          <div className="bg-gray-900 border border-gray-700 rounded-lg p-6 lg:col-span-2">
            <h3 className="font-mono text-lg text-cyan-300 mb-4">{'>'} Predicted Level Trend</h3>
            <svg className="w-full h-40 bg-gray-950 rounded" viewBox="0 0 100 100" preserveAspectRatio="none">
              <polyline fill="none" stroke="#06b6d4" strokeWidth="2" points={chartPoints} />
            </svg>
            <p className="font-mono text-gray-400 mt-3">
              Current Predicted Level: <span className="text-white">{sensorData.predictedLevel.toFixed(2)}m</span>
            </p>
          </div>
        </div>
      </div>

      {/* ── Row 2: Quantum & Hybrid Gauges ── */}
      <div>
        <h2 className="text-2xl font-bold font-mono text-purple-400 mb-4">// HYBRID CLASSICAL–QUANTUM RISK</h2>
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

          {/* Classical Risk gauge */}
          <div className="bg-gray-900 border border-gray-700 rounded-lg p-6 flex flex-col items-center justify-center">
            <h3 className="font-mono text-lg text-cyan-300 mb-4">{'>'} Classical Risk</h3>
            <RingGauge value={sensorData.classicalRiskScore} label="ML Model" accentColor="#06b6d4" />
            <p className={`mt-3 font-mono text-sm font-bold ${classicalColor}`}>
              {sensorData.classicalRiskScore.toFixed(3)} — {classicalLabel}
            </p>
          </div>

          {/* Quantum Risk gauge */}
          <div className="bg-gray-900 border border-purple-900 rounded-lg p-6 flex flex-col items-center justify-center">
            <h3 className="font-mono text-lg text-purple-400 mb-4">{'>'} Quantum Risk</h3>
            <RingGauge value={sensorData.quantumRiskScore} label="Qiskit Aer" accentColor="#a855f7" />
            <p className={`mt-3 font-mono text-sm font-bold ${quantumColor}`}>
              {sensorData.quantumRiskScore.toFixed(3)} — {quantumLabel}
            </p>
          </div>

          {/* Hybrid Risk gauge */}
          <div className="bg-gray-900 border border-yellow-900 rounded-lg p-6 flex flex-col items-center justify-center">
            <h3 className="font-mono text-lg text-yellow-300 mb-4">{'>'} Hybrid Risk</h3>
            <RingGauge value={sensorData.hybridRiskScore} label="50% Classical + 50% Quantum" accentColor="#eab308" />
            <p className={`mt-3 font-mono text-sm font-bold ${hybridColor}`}>
              {sensorData.hybridRiskScore.toFixed(3)} — {hybridLabel}
            </p>
          </div>
        </div>
      </div>

      {/* ── Row 3: Side-by-side Comparison Bars ── */}
      <div className="bg-gray-900 border border-gray-700 rounded-lg p-6">
        <h3 className="font-mono text-xl text-yellow-300 mb-5">{'>'} Risk Score Comparison</h3>
        <div className="space-y-4">

          {/* Classical */}
          <div>
            <div className="flex justify-between font-mono text-sm mb-1">
              <span className="text-cyan-300">Classical (ML)</span>
              <span className="text-white">{sensorData.classicalRiskScore.toFixed(3)}</span>
            </div>
            <div className="h-3 w-full bg-gray-700 rounded-full overflow-hidden">
              <div
                className="h-full bg-cyan-500 rounded-full transition-all duration-500"
                style={{ width: barWidth(sensorData.classicalRiskScore) }}
              />
            </div>
          </div>

          {/* Quantum */}
          <div>
            <div className="flex justify-between font-mono text-sm mb-1">
              <span className="text-purple-400">Quantum (Qiskit Aer)</span>
              <span className="text-white">{sensorData.quantumRiskScore.toFixed(3)}</span>
            </div>
            <div className="h-3 w-full bg-gray-700 rounded-full overflow-hidden">
              <div
                className="h-full bg-purple-500 rounded-full transition-all duration-500"
                style={{ width: barWidth(sensorData.quantumRiskScore) }}
              />
            </div>
          </div>

          {/* Hybrid */}
          <div>
            <div className="flex justify-between font-mono text-sm mb-1">
              <span className="text-yellow-300">Hybrid (Blended)</span>
              <span className="text-white">{sensorData.hybridRiskScore.toFixed(3)}</span>
            </div>
            <div className="h-3 w-full bg-gray-700 rounded-full overflow-hidden">
              <div
                className={`h-full rounded-full transition-all duration-500 ${getRiskBarColor(sensorData.hybridRiskScore)}`}
                style={{ width: barWidth(sensorData.hybridRiskScore) }}
              />
            </div>
          </div>
        </div>

        <p className="font-mono text-xs text-gray-500 mt-4">
          Hybrid = 0.5 × Classical + 0.5 × Quantum | Quantum circuit: 2-qubit RY + CX (local Qiskit Aer)
        </p>
      </div>

      {/* ── Row 4: Sensor Metrics ── */}
      <div className="bg-gray-900 border border-gray-700 rounded-lg p-6">
        <h3 className="font-mono text-xl text-gray-300 mb-4">{'>'} Sensor Metrics</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 font-mono text-sm">
          <p className="text-gray-400">Water Level: <span className="text-white">{sensorData.waterLevel.toFixed(2)}m</span></p>
          <p className="text-gray-400">Rate of Change: <span className="text-white">{sensorData.rateOfChange.toFixed(2)}</span></p>
          <p className="text-gray-400">System Status: <span className={
            status === Status.ALERT ? 'text-red-500' :
            status === Status.CAUTION ? 'text-yellow-500' :
            'text-cyan-400'
          }>{status}</span></p>
          <p className="text-gray-400">
            Classical Risk: <span className={`font-bold ${classicalColor}`}>{sensorData.classicalRiskScore.toFixed(3)} ({classicalLabel})</span>
          </p>
          <p className="text-gray-400">
            Quantum Risk: <span className={`font-bold ${quantumColor}`}>{sensorData.quantumRiskScore.toFixed(3)} ({quantumLabel})</span>
          </p>
          <p className="text-gray-400">
            Hybrid Risk: <span className={`font-bold ${hybridColor}`}>{sensorData.hybridRiskScore.toFixed(3)} ({hybridLabel})</span>
          </p>
        </div>
      </div>

      {/* ── Row 5: Latency Metrics ── */}
      <div className="bg-gray-900 border border-gray-700 rounded-lg p-6">
        <h3 className="font-mono text-xl text-blue-300 mb-4">{'>'} Service Latency</h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 font-mono text-sm">
          <div className="flex flex-col items-center bg-gray-950 rounded-lg p-4">
            <p className="text-gray-400 mb-1">Classical (ML)</p>
            <p className="text-2xl font-bold text-cyan-300">{sensorData.classicalLatencyMs}<span className="text-sm font-normal text-gray-400"> ms</span></p>
          </div>
          <div className="flex flex-col items-center bg-gray-950 rounded-lg p-4">
            <p className="text-gray-400 mb-1">Quantum (Aer)</p>
            <p className="text-2xl font-bold text-purple-300">{sensorData.quantumLatencyMs}<span className="text-sm font-normal text-gray-400"> ms</span></p>
          </div>
          <div className="flex flex-col items-center bg-gray-950 rounded-lg p-4">
            <p className="text-gray-400 mb-1">Total (End-to-end)</p>
            <p className="text-2xl font-bold text-yellow-300">{sensorData.totalLatencyMs}<span className="text-sm font-normal text-gray-400"> ms</span></p>
          </div>
        </div>
      </div>

      {/* ── Row 6: Quantum Amplification Indicator ── */}
      <div className="bg-gray-900 border border-gray-700 rounded-lg p-6">
        <h3 className="font-mono text-xl text-green-300 mb-4">{'>'} Quantum Amplification</h3>
        <div className="flex flex-col md:flex-row items-center gap-6">
          <div className="flex flex-col items-center">
            <p className={`font-mono text-4xl font-bold ${getAmplificationColor(sensorData.quantumAmplification)}`}>
              {sensorData.quantumAmplification >= 0 ? '+' : ''}{sensorData.quantumAmplification.toFixed(4)}
            </p>
            <p className={`font-mono text-sm mt-2 ${getAmplificationColor(sensorData.quantumAmplification)}`}>
              {getAmplificationLabel(sensorData.quantumAmplification)}
            </p>
          </div>
          <div className="flex-1 font-mono text-sm text-gray-400 space-y-1">
            <p>= hybridRiskScore − classicalRiskScore</p>
            <p>= {sensorData.hybridRiskScore.toFixed(4)} − {sensorData.classicalRiskScore.toFixed(4)}</p>
            <p className="text-xs text-gray-500 pt-2">
              Positive → quantum raises alert level beyond classical model.<br />
              Negative → quantum dampens classical signal. Useful for Phase 3 weight tuning.
            </p>
          </div>
        </div>
      </div>

      {/* ── Row 7: Drift Monitor ── */}
      <div className={`rounded-lg p-6 border ${sensorData.driftAlert ? 'border-red-500 bg-red-950 bg-opacity-30' : 'border-gray-700 bg-gray-900'}`}>
        <h3 className={`font-mono text-xl mb-4 ${sensorData.driftAlert ? 'text-red-400' : 'text-orange-300'}`}>
          {'>'} Risk Drift Monitor
        </h3>

        {sensorData.driftAlert && (
          <div className="mb-4 flex items-center gap-3 bg-red-900 border border-red-500 rounded-lg px-4 py-3">
            <span className="text-red-300 text-2xl animate-pulse">⚠</span>
            <div className="font-mono text-sm">
              <p className="text-red-300 font-bold">RISK DRIFT ALERT</p>
              <p className="text-red-400">Hybrid risk has shifted more than {'>'}15% from rolling average. Investigate sensor or model behaviour.</p>
            </div>
          </div>
        )}

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 font-mono text-sm">
          <div className="flex flex-col items-center bg-gray-950 rounded-lg p-4">
            <p className="text-gray-400 mb-1">Rolling Average</p>
            <p className="text-2xl font-bold text-orange-300">{sensorData.rollingAverage.toFixed(4)}</p>
            <p className="text-xs text-gray-500 mt-1">last 20 hybrid scores</p>
          </div>
          <div className="flex flex-col items-center bg-gray-950 rounded-lg p-4">
            <p className="text-gray-400 mb-1">Current Drift</p>
            <p className={`text-2xl font-bold ${Math.abs(sensorData.drift) > 0.15 ? 'text-red-400' : Math.abs(sensorData.drift) > 0.08 ? 'text-yellow-400' : 'text-green-400'}`}>
              {sensorData.drift >= 0 ? '+' : ''}{sensorData.drift.toFixed(4)}
            </p>
            <p className="text-xs text-gray-500 mt-1">current − avg | threshold ±0.15</p>
          </div>
          <div className="flex flex-col items-center bg-gray-950 rounded-lg p-4">
            <p className="text-gray-400 mb-1">Alert Status</p>
            <p className={`text-2xl font-bold ${sensorData.driftAlert ? 'text-red-400 animate-pulse' : 'text-green-400'}`}>
              {sensorData.driftAlert ? 'DRIFT' : 'STABLE'}
            </p>
            <p className="text-xs text-gray-500 mt-1">{sensorData.driftAlert ? '|drift| > 0.15' : '|drift| ≤ 0.15'}</p>
          </div>
        </div>
      </div>

    </div>
  );
};

export default AnalyticsView;

