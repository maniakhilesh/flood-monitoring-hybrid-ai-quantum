import React, { Suspense, lazy, useState, useEffect, useMemo } from 'react';
import { initializeApp } from 'firebase/app';
import { getDatabase, ref, onValue, off } from 'firebase/database';
import { SensorData, Status, View } from '@/types';
import MonitorView from './components/MonitorView';

const AnalyticsView = lazy(() => import('./components/AnalyticsView'));
const MapView = lazy(() => import('./components/MapView'));

const firebaseConfig = {
  apiKey: import.meta.env.VITE_FIREBASE_API_KEY,
  authDomain: import.meta.env.VITE_FIREBASE_AUTH_DOMAIN,
  databaseURL: import.meta.env.VITE_FIREBASE_DATABASE_URL,
  projectId: import.meta.env.VITE_FIREBASE_PROJECT_ID,
  storageBucket: import.meta.env.VITE_FIREBASE_STORAGE_BUCKET,
  messagingSenderId: import.meta.env.VITE_FIREBASE_MESSAGING_SENDER_ID,
  appId: import.meta.env.VITE_FIREBASE_APP_ID,
  measurementId: import.meta.env.VITE_FIREBASE_MEASUREMENT_ID,
};

const requiredFirebaseKeys = [
  'VITE_FIREBASE_API_KEY',
  'VITE_FIREBASE_AUTH_DOMAIN',
  'VITE_FIREBASE_DATABASE_URL',
  'VITE_FIREBASE_PROJECT_ID',
  'VITE_FIREBASE_STORAGE_BUCKET',
  'VITE_FIREBASE_MESSAGING_SENDER_ID',
  'VITE_FIREBASE_APP_ID',
];

requiredFirebaseKeys.forEach((key) => {
  if (!import.meta.env[key]) {
    throw new Error(`Missing required environment variable: ${key}`);
  }
});

const app = initializeApp(firebaseConfig);
const database = getDatabase(app);

const parseNumber = (value: unknown, fallback = 0): number => {
  if (typeof value === 'number' && Number.isFinite(value)) {
    return value;
  }
  if (typeof value === 'string') {
    const parsed = parseFloat(value);
    if (Number.isFinite(parsed)) {
      return parsed;
    }
  }
  return fallback;
};


const Header: React.FC = () => (
  <header className="absolute top-0 left-0 right-0 p-4 bg-black bg-opacity-30 backdrop-blur-sm z-10">
    <h1 className="text-xl md:text-2xl font-bold text-cyan-400 font-mono tracking-wider">
      // SMART FLOOD MONITORING & ALERT SYSTEM
    </h1>
  </header>
);

const Navigation: React.FC<{ activeView: View; setActiveView: (view: View) => void }> = ({ activeView, setActiveView }) => {
  const navItems: { id: View; label: string; icon: React.ReactElement }[] = [
    { id: 'monitor', label: 'Monitor', icon: <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" /></svg> },
    { id: 'analytics', label: 'Predictive Analytics', icon: <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" /></svg> },
    { id: 'map', label: 'Geo-Map View', icon: <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" /><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" /></svg> },
  ];

  return (
    <nav className="flex justify-center p-4 space-x-2 md:space-x-4">
      {navItems.map(item => {
        const isActive = activeView === item.id;
        return (
          <button
            key={item.id}
            onClick={() => setActiveView(item.id)}
            className={`flex items-center justify-center px-4 py-2 text-sm font-semibold rounded-md transition-all duration-300 ease-in-out border-2 ${
              isActive
                ? 'bg-cyan-400 text-gray-900 border-cyan-400 shadow-cyan'
                : 'bg-gray-800 text-cyan-300 border-gray-700 hover:bg-gray-700 hover:border-cyan-500'
            }`}
          >
            {item.icon}
            <span className="hidden md:inline">{item.label}</span>
          </button>
        );
      })}
    </nav>
  );
};

const LazyFallback: React.FC = () => (
  <div className="flex items-center justify-center h-full text-cyan-400 font-mono text-lg">
    LOADING MODULE...
  </div>
);


const App: React.FC = () => {
  const [activeView, setActiveView] = useState<View>('monitor');
  const [sensorData, setSensorData] = useState<SensorData | null>(null);
  const [predictedHistory, setPredictedHistory] = useState<number[]>([]);

  // --- Real-time Firebase Data Listener ---
  useEffect(() => {
    const sensorRef = ref(database, '/sensors/S001/latest');

    const unsubscribe = onValue(sensorRef, (snapshot) => {
        const data = snapshot.val();
        if (data) {
        const waterLevel = parseNumber(data.waterLevel, parseNumber(data.level_m));
        const predictedLevel = parseNumber(data.predictedLevel, waterLevel);

        const normalizedData: SensorData = {
          timestamp: parseNumber(data.timestamp, Date.now()),
          waterLevel,
          rateOfChange: parseNumber(data.rateOfChange, 0),
          floodProbability: parseNumber(data.floodProbability, 0),
          predictedLevel,
          classicalRiskScore: parseNumber(data.classicalRiskScore, 0),
          quantumRiskScore: parseNumber(data.quantumRiskScore, 0),
          hybridRiskScore: parseNumber(data.hybridRiskScore, 0),
          quantumAmplification: parseNumber(data.quantumAmplification, 0),
          classicalLatencyMs: parseNumber(data.classicalLatencyMs, 0),
          quantumLatencyMs: parseNumber(data.quantumLatencyMs, 0),
          totalLatencyMs: parseNumber(data.totalLatencyMs, 0),
          rollingAverage: parseNumber(data.rollingAverage, 0),
          drift: parseNumber(data.drift, 0),
          driftAlert: data.driftAlert === true,
          classicalWeightUsed: parseNumber(data.classicalWeightUsed, 0.6),
          quantumWeightUsed: parseNumber(data.quantumWeightUsed, 0.4),
          level_m: waterLevel,
        };

        setSensorData(normalizedData);
        setPredictedHistory((previous) => [...previous, predictedLevel].slice(-20));
        }
    });

    return () => off(sensorRef, 'value', unsubscribe);
  }, []);

  const status: Status = useMemo(() => {
    if (!sensorData) return Status.SAFE;
    if (sensorData.waterLevel > 2.0) return Status.ALERT;
    if (sensorData.waterLevel > 1.5) return Status.CAUTION;
    return Status.SAFE;
  }, [sensorData]);
  
  const lastUpdated = useMemo(() => {
    if (!sensorData || !sensorData.timestamp) return 'N/A';
    // Use Intl for better locale formatting
    return new Intl.DateTimeFormat(undefined, { dateStyle: 'medium', timeStyle: 'long' }).format(new Date(sensorData.timestamp));
  }, [sensorData]);


  const renderView = () => {
    if (!sensorData) {
      return (
        <div className="flex flex-col items-center justify-center h-full text-cyan-400">
          <svg className="w-16 h-16 animate-spin" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
          </svg>
          <p className="mt-4 text-xl font-mono">ESTABLISHING DATALINK...</p>
        </div>
      );
    }

    switch (activeView) {
      case 'monitor':
        return <MonitorView sensorData={sensorData} status={status} lastUpdated={lastUpdated} />;
      case 'analytics':
        return (
          <Suspense fallback={<LazyFallback />}>
            <AnalyticsView status={status} sensorData={sensorData} predictedHistory={predictedHistory} />
          </Suspense>
        );
      case 'map':
        return (
          <Suspense fallback={<LazyFallback />}>
            <MapView />
          </Suspense>
        );
      default:
        return null;
    }
  };

  return (
    <div className="min-h-screen text-white font-sans bg-gray-900 flex flex-col items-center justify-center p-4 pt-20">


      <Header />
      <div className="w-full max-w-7xl flex-grow flex flex-col">
        <Navigation activeView={activeView} setActiveView={setActiveView} />
        <main className="flex-grow bg-black bg-opacity-20 rounded-lg border border-gray-700 p-4 md:p-6 mt-4">
          {renderView()}
        </main>
      </div>
    </div>
  );
};

export default App;
