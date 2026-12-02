import {test} from 'node:test';
import assert from 'node:assert/strict';
import {candidatePresentation} from '../candidate-labels.js';

test('classifications distinguish lomo from pothole without confirming a defect', () => {
  const lomo = candidatePresentation({classification: {status: 'CLASSIFIED', proposed_event_type: 'LOMO_DE_TORO', signal_context: 'TRANQUILA_PROVISIONAL'}, severity: 'MEDIA'});
  assert.equal(lomo.title, 'Posible lomo de toro');
  assert.match(lomo.description, /Experimental.*requiere revisión/);
  assert.match(lomo.description, /tranquila provisional/);
  assert.match(lomo.description, /Intensidad de señal V0: MEDIA/);
  assert.doesNotMatch(lomo.description, /%|confirmado|pavimento bueno/);
  const bache = candidatePresentation({classification: {status: 'CLASSIFIED', proposed_event_type: 'BACHE'}});
  assert.notEqual(bache.color, lomo.color);
});

test('old, unavailable or unknown outputs retain a V0 candidate without inventing a class', () => {
  for (const properties of [{}, {classification: {status: 'NOT_EVALUATED', proposed_event_type: 'LOMO_DE_TORO'}},
    {classification: {status: 'CLASSIFIED', proposed_event_type: 'NEW_CLASS'}}]) {
    const result = candidatePresentation(properties);
    assert.match(result.title, /sin tipo/);
    assert.match(result.description, /no disponible/);
  }
});
