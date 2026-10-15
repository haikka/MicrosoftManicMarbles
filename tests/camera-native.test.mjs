import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {nativeCameraMatrix,nativeProject,NORMAL_CAMERA_MATRIX} from '../outputs/browser/camera.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-camera-projection.json',import.meta.url)));
test('camera matrices and 2736 projected vertices match original x86 helpers',()=>{
 for(const c of fixture.cases){const matrix=nativeCameraMatrix(c.eye,c.target,c.up);assert.deepEqual(matrix,c.matrix,c.name);for(let i=0;i<fixture.points.length;i++)assert.deepEqual(nativeProject(fixture.points[i],matrix,fixture.focal),c.projected[i],`${c.name} point${i}`);}
 assert.deepEqual(NORMAL_CAMERA_MATRIX,fixture.cases[1].matrix);
});
test('original DirectDraw transfer reverses software-framebuffer rows',()=>assert.deepEqual(fixture.row_copy,[8,9,10,11,4,5,6,7,0,1,2,3]));

test('renderer uses native world projection and the verified display row direction',async()=>{
 const {Renderer}=await import('../outputs/browser/render.mjs');
 const renderer=new Renderer({getContext:()=>({})},{}),c=fixture.cases[1];
 for(let i=0;i<fixture.points.length;i++){
  const p=fixture.points[i],screen=renderer.project(...p.map(v=>v/65536));assert.equal(screen.x,c.projected[i][0]/65536);assert.equal(screen.y,239-c.projected[i][1]/65536);
 }
 assert(renderer.project(0,3).y>renderer.project(0,-3).y);
 assert(renderer.project(0,0,2).y<renderer.project(0,0,0).y);
 assert(renderer.project(0,0,2).s>renderer.project(0,0,0).s);
});

test('projection LUT edges and signed slow-division path match x86',()=>{
 const identity=[65536,0,0,0,0,65536,0,0,0,0,65536,0,0,0,0,65536];
 for(const c of fixture.edge_cases)assert.deepEqual(nativeProject(c.point,identity),c.projected,`depth${c.point[2]}`);
});
