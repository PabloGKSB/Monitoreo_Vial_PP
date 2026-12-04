import test from 'node:test';
import assert from 'node:assert/strict';
import {filterEvents, filterJobs} from '../view-filters.js';

test('history filters only the supplied page, combines status and search, and preserves source rows', () => {
  const rows = [{filename: 'Ruta Norte.zip', status: 'COMPLETED'}, {filename: 'Ruta Sur.zip', status: 'QUEUED'}];
  assert.deepEqual(filterJobs(rows, ' NORTE ', 'COMPLETED'), [rows[0]]);
  assert.deepEqual(filterJobs(rows, 'Norte', 'QUEUED'), []);
  assert.deepEqual(filterJobs(rows), rows);
});

test('event filters combine real severity, date, score, speed and GPS without inventing missing values', () => {
  const rows = [
    {event_id: 'EVT-1', severity: 'LEVE', timestamp: '2026-11-25T12:00:00Z', event_score: 4, speed_kmh: 30, gps_status: 'OK'},
    {event_id: 'EVT-2', severity: 'ALTA', timestamp: '2026-11-26T12:00:00Z', event_score: 7, speed_kmh: null, gps_status: 'NO_GPS'},
  ];
  assert.deepEqual(filterEvents(rows, {query: 'evt', severities: ['LEVE'], from: '2026-11-25T11:00:00Z', until: '2026-11-25T13:00:00Z', score: '3.5', speed: '20', gps: 'OK'}), [rows[0]]);
  assert.deepEqual(filterEvents(rows, {speed: '0', gps: 'NO_GPS'}), []);
  assert.deepEqual(filterEvents(rows, {score: '8'}), []);
  assert.deepEqual(filterEvents(rows, {severities: []}), []);
  assert.equal(rows[1].speed_kmh, null);
});

test('date filters keep exact boundaries and exclude undated events when a date is required', () => {
  const rows = [{event_id: 'A', timestamp: '2026-11-25T12:00:00Z'}, {event_id: 'B', timestamp: null}];
  assert.deepEqual(filterEvents(rows, {from: '2026-11-25T12:00:00Z', until: '2026-11-25T12:00:00Z'}), [rows[0]]);
  assert.deepEqual(filterEvents(rows), rows);
});
