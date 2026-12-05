import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';

const firmware = readFileSync('firmware/src/main.cpp', 'utf8');
const settings = readFileSync('firmware/data/settings.js', 'utf8');
const html = readFileSync('firmware/data/index.html', 'utf8');

function numbers(source, pattern, label) {
  const match = source.match(pattern);
  assert.ok(match, label + ' declaration must exist');
  return match[1].match(/\\d+/g).map(Number).sort((a, b) => a - b);
}

const firmwarePins = numbers(
  firmware,
  /ALLOWED_LED_PINS\\[\\]\\s*=\\s*\\{([\\s\\S]*?)\\}/,
  'Firmware LED allow-list'
);
const uiPins = numbers(
  settings,
  /const LED_PINS\\s*=\\s*\\[([\\s\\S]*?)\\]/,
  'Web UI LED allow-list'
);
assert.deepEqual(uiPins, firmwarePins,
  'Web UI LED choices must exactly match the firmware allow-list');

const routeBlock = firmware.match(/static const StaticRoute routes\\[\\]\\s*=\\s*\\{([\\s\\S]*?)\\n\\s*\\};/);
assert.ok(routeBlock, 'ESP32 static route table must exist');
const servedFiles = new Set(
  Array.from(routeBlock[1].matchAll(/\\{\\s*"[^"]+"\\s*,\\s*"([^"]+)"/g), m => m[1].replace(/^\\//, ''))
);
for (const asset of ['index.html', 'style.css', 'app.js', 'dashboard.js', 'settings.js', 'calibration.js', 'Vazirmatn-subset.woff2']) {
  assert.ok(servedFiles.has(asset), 'ESP32 must serve ' + asset);
  assert.ok(existsSync('firmware/data/' + asset), 'SPIFFS source asset must exist: ' + asset);
}

for (const asset of ['style.css', 'app.js', 'Vazirmatn-subset.woff2']) {
  assert.ok(html.includes(asset), 'index.html must reference ' + asset);
}

console.log('ESP32 web UI contract checks passed: GPIO allow-list and SPIFFS assets are aligned.');
