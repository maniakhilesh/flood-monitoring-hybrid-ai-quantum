import fs from 'fs';
import path from 'path';

const distAssetsDir = path.join(process.cwd(), 'dist', 'assets');

if (!fs.existsSync(distAssetsDir)) {
  console.error('[Build Guard] dist/assets not found. Run build first.');
  process.exit(1);
}

const files = fs.readdirSync(distAssetsDir).filter((name) => name.endsWith('.js'));
if (files.length === 0) {
  console.error('[Build Guard] No JS files found in dist/assets.');
  process.exit(1);
}

const bundled = files.map((name) => fs.readFileSync(path.join(distAssetsDir, name), 'utf8')).join('\n');

const undefinedPatterns = [
  /apiKey\s*:\s*void 0/,
  /apiKey\s*:\s*undefined/,
  /projectId\s*:\s*void 0/,
  /projectId\s*:\s*undefined/,
  /databaseURL\s*:\s*void 0/,
  /databaseURL\s*:\s*undefined/,
];

if (undefinedPatterns.some((pattern) => pattern.test(bundled))) {
  console.error('[Build Guard] Firebase config contains undefined values in dist bundle.');
  process.exit(1);
}

const requiredMarkers = [
  'apiKey:',
  'projectId:',
  'databaseURL:',
];

const missingMarkers = requiredMarkers.filter((marker) => !bundled.includes(marker));
if (missingMarkers.length > 0) {
  console.error('[Build Guard] Firebase config markers missing in dist bundle:', missingMarkers.join(', '));
  process.exit(1);
}

console.log('[Build Guard] Dist Firebase config validation passed.');
