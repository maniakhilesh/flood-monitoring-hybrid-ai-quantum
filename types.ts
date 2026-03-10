
export interface SensorData {
  timestamp: number;
  waterLevel: number;
  rateOfChange: number;
  floodProbability: number;
  predictedLevel: number;
  classicalRiskScore: number;
  quantumRiskScore: number;
  hybridRiskScore: number;
  // Phase 2.5 — Observability fields
  quantumAmplification: number;
  classicalLatencyMs: number;
  quantumLatencyMs: number;
  totalLatencyMs: number;
  rollingAverage: number;
  drift: number;
  driftAlert: boolean;
  // Phase 3 — Adaptive weighting
  classicalWeightUsed: number;
  quantumWeightUsed: number;
  level_m?: number;
}

export enum Status {
  SAFE = 'SAFE',
  CAUTION = 'CAUTION',
  ALERT = 'ALERT',
}

export type View = 'monitor' | 'analytics' | 'map';
