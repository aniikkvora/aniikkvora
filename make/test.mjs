import assert from 'node:assert/strict';
import { age } from './make.mjs';
const d = s => new Date(`${s}T12:00:00Z`);
assert.equal(age(d('2024-08-04'), d('2026-12-23')), '2 years, 4 months, 19 days');
assert.equal(age(d('2024-08-04'), d('2026-08-04')), '2 years');
assert.equal(age(d('2024-01-31'), d('2024-03-01')), '1 month, 1 day');
assert.equal(age(d('2024-08-04'), d('2025-07-05')), '11 months, 1 day');
console.log('all good');
