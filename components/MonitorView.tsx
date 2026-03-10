import React from 'react';
// FIX: Using absolute alias for types
import { SensorData, Status } from '@/types'; 
import CircularGauge from './CircularGauge'; // Keep relative path for sibling component

interface MonitorViewProps {
  sensorData: SensorData;
  status: Status;
  lastUpdated: string;
}

const statusStyles = {
    [Status.SAFE]: "text-cyan-400",
    [Status.CAUTION]: "text-yellow-400",
    [Status.ALERT]: "text-red-500 animate-pulse-glow"
};

const statusTextShadow = {
    [Status.SAFE]: "none",
    [Status.CAUTION]: "none",
    [Status.ALERT]: "0 0 8px #ef4444, 0 0 12px #ef4444"
};

const MonitorView: React.FC<MonitorViewProps> = ({ sensorData, status, lastUpdated }) => {
  const MAX_LEVEL = 4.0; // Max level in meters for gauge visualization

  return (
    <div className="flex flex-col lg:flex-row items-center justify-center h-full gap-8 lg:gap-16">
      <div className="flex-shrink-0">
        <CircularGauge value={sensorData.waterLevel} maxValue={MAX_LEVEL} status={status} />
      </div>
      <div className="text-center lg:text-left">
        <p className="font-mono text-lg text-gray-400">// SYSTEM STATUS</p>
        <h2 className={`font-mono text-5xl md:text-7xl font-bold tracking-widest my-2 ${statusStyles[status]}`} style={{ textShadow: statusTextShadow[status] }}>
          {status}
        </h2>
        <div className="mt-6 border-t border-gray-700 pt-4">
            <p className="font-mono text-md text-gray-500">Last Update:</p>
            <p className="font-mono text-lg text-green-400">{lastUpdated}</p>
        </div>
      </div>
    </div>
  );
};

export default MonitorView;

