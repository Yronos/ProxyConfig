import assert from 'node:assert/strict';
import test from 'node:test';
import { operate } from './operate.mjs';

test('subtracts a partial overlap, instead of dropping the entire parent network', () => {
  assert.deepEqual(operate(['10.0.0.0/24'], ['10.0.0.0/25'], 'difference'), ['10.0.0.128/25']);
});
test('intersection cuts source networks at reference boundaries', () => {
  assert.deepEqual(operate(['10.0.0.0/24'], ['10.0.0.0/25'], 'intersection'), ['10.0.0.0/25']);
  assert.deepEqual(operate(['10.0.0.0/24'], [], 'intersection'), []);
});
test('IPv6 stays independent from IPv4', () => {
  assert.deepEqual(operate(['2001:db8::/32'], ['2001:db8::/33'], 'difference'), ['2001:db8:8000::/33']);
  assert.deepEqual(operate(['10.0.0.0/24'], ['2001:db8::/32'], 'intersection'), []);
});
