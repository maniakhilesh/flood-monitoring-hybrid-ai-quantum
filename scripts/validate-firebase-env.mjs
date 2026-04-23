import fs from 'fs';
import path from 'path';

const root = process.cwd();
const envPath = path.join(root, '.env');

const requiredKeys = [
  'VITE_FIREBASE_API_KEY',
  'VITE_FIREBASE_AUTH_DOMAIN',
  'VITE_FIREBASE_DATABASE_URL',
  'VITE_FIREBASE_PROJECT_ID',
  'VITE_FIREBASE_STORAGE_BUCKET',
  'VITE_FIREBASE_MESSAGING_SENDER_ID',
  'VITE_FIREBASE_APP_ID',
];

const envFromFile = new Map();
if (fs.existsSync(envPath)) {
  const lines = fs.readFileSync(envPath, 'utf8').split(/\r?\n/);
  for (const line of lines) {
    if (!line || line.trim().startsWith('#')) continue;
    const index = line.indexOf('=');
    if (index === -1) continue;
    const key = line.slice(0, index).trim();
    const value = line.slice(index + 1).trim();
    envFromFile.set(key, value);
  }
}

const missing = requiredKeys.filter((key) => {
  const processValue = process.env[key];
  const fileValue = envFromFile.get(key);
  const value = processValue ?? fileValue;
  return value === undefined || value === null || value === '';
});

if (missing.length > 0) {
  console.error('[Build Guard] Missing required Firebase env variables:');
  for (const key of missing) {
    console.error(`- ${key}`);
  }
  process.exit(1);
}

console.log('[Build Guard] Firebase env validation passed.');
