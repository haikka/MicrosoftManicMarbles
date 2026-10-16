import {nativeBumperDepthStart} from './bumper-depth.mjs';
import {BUMPER_FACES} from './bumper-geometry-data.mjs';
import {nativeBumperVertices} from './bumper-visuals.mjs';
import {nativeMeshProjection} from './camera.mjs';
import {nativeMeshBinding} from './mesh-bindings.mjs';
export function nativeBumperNodes(bumper,cameraMatrix){
 const depth=bumper.depth??nativeBumperDepthStart(bumper.y);
 const projected=nativeMeshProjection(nativeBumperVertices(bumper.visual),[bumper.x,bumper.y,0],[0,0,0],cameraMatrix);
 // Newly inserted equal-key faces precede earlier faces (original4235f0).
 return depth.order.map(index=>{const face=BUMPER_FACES[index];return ({...face,...nativeMeshBinding(projected,face.indices,{kind:'indexedQuad',flags:face.flags&0x7fffffff}),priority:depth.priorities.get(index)});});
}
