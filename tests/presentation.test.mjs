import test from 'node:test';
import assert from 'node:assert/strict';
import {RoundOutro} from '../outputs/browser/presentation.mjs';
test('round outro holds the field, fades, and completes exactly once',()=>{const outro=new RoundOutro();assert.equal(outro.advance(1199),false);assert.equal(outro.opacity,0);assert.equal(outro.advance(176),false);assert.equal(outro.opacity,.5);assert.equal(outro.advance(175),true);assert.equal(outro.opacity,1);assert.equal(outro.advance(5000),false);});
test('hidden pages and open dialogs do not consume the round outro',()=>{const outro=new RoundOutro();outro.advance(500);assert.equal(outro.advance(10000,true),false);assert.equal(outro.elapsed,500);assert.equal(outro.advance(1050),true);});
