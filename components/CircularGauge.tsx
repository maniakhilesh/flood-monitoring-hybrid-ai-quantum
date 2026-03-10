import React from 'react';
// FIX: Using absolute alias for types
import { Status } from '@/types'; 

interface CircularGaugeProps {
  value: number;
  maxValue: number;
  status: Status;
}

const statusConfig = {
  [Status.SAFE]: { color: 'text-cyan-glow', stroke: '#06b6d4' },
  [Status.CAUTION]: { color: 'text-yellow-glow', stroke: '#f59e0b' },
  [Status.ALERT]: { color: 'text-red-glow', stroke: '#ef4444' },
};

const CircularGauge: React.FC<CircularGaugeProps> = ({ value, maxValue, status }) => {
  const size = 280;
  const strokeWidth = 20;
  const center = size / 2;
  const radius = center - strokeWidth;
  const circumference = 2 * Math.PI * radius;

  // Ensure progress calculation handles potential zero maxValue
  const progress = maxValue > 0 ? Math.min(value / maxValue, 1) : 0;
  const offset = circumference - progress * circumference;

  const { color, stroke } = statusConfig[status];

  return (
    <div className="relative" style={{ width: size, height: size }}>
      <svg className="w-full h-full transform -rotate-90" viewBox={`0 0 ${size} ${size}`}>
        <circle
          className="text-gray-700"
          stroke="currentColor"
          strokeWidth={strokeWidth}
          fill="transparent"
          r={radius}
          cx={center}
          cy={center}
        />
        <circle
          stroke={stroke}
          strokeWidth={strokeWidth}
          strokeLinecap="round"
          fill="transparent"
          r={radius}
          cx={center}
          cy={center}
          style={{
            strokeDasharray: circumference,
            strokeDashoffset: offset,
            transition: 'stroke-dashoffset 0.5s ease-out, stroke 0.5s ease-out',
          }}
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <span className={`font-mono text-6xl font-bold ${color}`} style={{ textShadow: `0 0 8px ${stroke}` }}>
          {/* Ensure value is a number before calling toFixed */}
          {typeof value === 'number' ? value.toFixed(2) : 'N/A'}
        </span>
        <span className="font-mono text-lg text-gray-400">meters</span>
      </div>
    </div>
  );
};

export default CircularGauge;

