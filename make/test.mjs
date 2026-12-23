import assert from 'node:assert/strict';
import { age, moon } from './make.mjs';
const d = s => new Date(`${s}T12:00:00Z`);
assert.equal(age(d('2024-08-04'), d('2026-12-23')), '2 years, 4 months, 19 days');
assert.equal(age(d('2024-08-04'), d('2026-08-04')), '2 years');
assert.equal(age(d('2024-01-31'), d('2024-03-01')), '1 month, 1 day');
assert.equal(age(d('2024-08-04'), d('2025-07-05')), '11 months, 1 day');
const off = (day, phase) => { const x = Math.abs(moon(new Date(day)) - phase) % 1; return Math.min(x, 1 - x) * 29.53; }; // days away from the real moon
assert.ok(off('2024-04-08T18:21Z', 0) < 1, 'new moon, the 2024 eclipse');
assert.ok(off('2025-03-14T06:55Z', .5) < 1, 'full moon, the March 2025 eclipse');
assert.ok(off('2026-08-12T17:37Z', 0) < 1, 'new moon, the August 2026 eclipse');
console.log('all good');
