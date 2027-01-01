import test from 'node:test';
import assert from 'node:assert/strict';
import { selectDeathClip } from '../death-variations.mjs';

test('selects named death clips and excludes unrelated clips', () => {
    const names = ['Idle', 'Death_Front', 'Dying_Left', 'Run'];
    assert.equal(selectDeathClip(names, 'Death_Front', true, '', () => 0), 'Death_Front');
    assert.equal(selectDeathClip(names, 'Death_Front', true, '', () => 0.99), 'Dying_Left');
});

test('avoids repeating the previous clip when alternatives exist', () => {
    assert.equal(selectDeathClip(['Death_A', 'Death_B'], 'Death_A', true, 'Death_A', () => 0), 'Death_B');
    assert.equal(selectDeathClip(['Death_A'], 'Death_A', true, 'Death_A', () => 0), 'Death_A');
});

test('supports a manually selected fallback and disabled randomization', () => {
    assert.equal(selectDeathClip(['Fall', 'Death_A'], 'Fall', false), 'Fall');
    assert.equal(selectDeathClip(['Fall', 'Death_A'], 'Fall', true, '', () => 0), 'Fall');
    assert.equal(selectDeathClip(['Idle'], 'Missing'), '');
    assert.equal(selectDeathClip([], ''), '');
});
