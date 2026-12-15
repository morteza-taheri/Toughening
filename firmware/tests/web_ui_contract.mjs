import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';

const firmware = readFileSync('firmware/src/main.cpp', 'utf8');
const settings = readFileSync('firmware/data/settings.js', 'utf8');
const dashboard = readFileSync('firmware/data/dashboard.js', 'utf8');
const css = readFileSync('firmware/data/style.css', 'utf8');
const html = readFileSync('firmware/data/index.html', 'utf8');

function numbers(source, pattern, label) {
  const match = source.match(pattern);
  assert.ok(match, label + ' declaration must exist');
  // Ignore numeric pin references in C++ comments inside initializer lists.
  const values = match[1].replace(/\/\/.*$/gm, '');
  return (values.match(/\d+/g) || []).map(Number).sort((a, b) => a - b);
}

const firmwarePins = numbers(
  firmware,
  /ALLOWED_LED_PINS\[\]\s*=\s*\{([\s\S]*?)\}/,
  'Firmware LED allow-list'
);
const uiPins = numbers(
  settings,
  /const LED_PINS\s*=\s*\[([\s\S]*?)\]/,
  'Web UI LED allow-list'
);
assert.deepEqual(uiPins, firmwarePins,
  'Web UI LED choices must exactly match the firmware allow-list');

const routeBlock = firmware.match(/static const StaticRoute routes\[\]\s*=\s*\{([\s\S]*?)\n\s*\};/);
assert.ok(routeBlock, 'ESP32 static route table must exist');
const servedFiles = new Set(
  Array.from(routeBlock[1].matchAll(/\{\s*"[^"]+"\s*,\s*"([^"]+)"/g), m => m[1].replace(/^\//, ''))
);
for (const asset of ['index.html', 'style.css', 'app.js', 'dashboard.js', 'settings.js', 'calibration.js', 'Vazirmatn-subset.woff2']) {
  assert.ok(servedFiles.has(asset), 'ESP32 must serve ' + asset);
  assert.ok(existsSync('firmware/data/' + asset), 'SPIFFS source asset must exist: ' + asset);
}

for (const asset of ['style.css', 'app.js', 'Vazirmatn-subset.woff2']) {
  assert.ok(html.includes(asset), 'index.html must reference ' + asset);
}

// The ESP32 dashboard must follow the 32-pressure + 2-shared-temperature
// topology: temperatures belong to the two line-wide sensors, never to stations.
assert.match(html, /id="shared-temperatures"/,
  'Dashboard must provide a dedicated shared-temperature section');
assert.match(dashboard, /sharedCells\s*=\s*\{[\s\S]*?upper:[\s\S]*?lower:/,
  'Dashboard must render separate upper and lower shared temperature readings');
assert.match(dashboard, /d\.shared_temperatures\s*&&\s*d\.shared_temperatures\[side\]/,
  'Dashboard must read the top-level shared_temperatures payload');
assert.match(dashboard, /t\.nz\s*=\s*\[1,\s*2\]\.map\([\s\S]*?channelCell\('pressure'\)/,
  'Each station must render pressure channels only');
assert.doesNotMatch(dashboard, /channelCell\('temperature'\)/,
  'Station cards must not create independent temperature channels');
assert.match(css, /\.shared-temp-section[\s\S]*?\.shared-temp-grid[\s\S]*?\.shared-temp-card/,
  'Shared upper/lower temperature cards must have dedicated responsive styling');

// Static UI assets are explicitly revalidated so an older SPIFFS page is not
// silently reused after a firmware UI update.
for (const asset of ['/', '/index.html', '/style.css', '/app.js', '/dashboard.js', '/settings.js', '/calibration.js']) {
  const route = routeBlock[1].split('\n').find(line => line.includes('"' + asset + '"'));
  assert.ok(route && /"no-cache"/.test(route),
    'Updated UI asset must be revalidated by the browser: ' + asset);
}

console.log('ESP32 web UI contract checks passed: GPIO allow-list, SPIFFS assets, and shared-temperature dashboard topology are aligned.');
