// Finite residual-limit check; this is not a whole framebuffer comparison.
import fs from 'node:fs';
import {createHash} from 'node:crypto';
import {SHADE_PALETTES} from '../outputs/browser/shade-data.mjs';
const cases=Object.entries(SHADE_PALETTES).map(([arena,shade])=>{
 const groups=new Map();shade.palette.forEach((rgb,i)=>{const key=rgb.join(',');if(!groups.has(key))groups.set(key,[]);groups.get(key).push(i);});
 const duplicates=[...groups.values()].filter(indices=>indices.length>1);let divergentDuplicateRgbResults=0;
 for(const indices of duplicates)for(let row=0;row<65;row++)if(new Set(indices.map(i=>shade.palette[shade.table[row*256+i]].join(','))).size>1)divergentDuplicateRgbResults++;
 return {arena:+arena,duplicateRgbGroups:duplicates.length,shadeRowsCompared:65,divergentDuplicateRgbResults};
});
const report={scope:'Evaluate duplicate-index ambiguity only for the recovered65-row destination shade tables. Does not prove whole palette-transition or arbitrary RGB Canvas equivalence.',sourceSha256:createHash('sha256').update(fs.readFileSync(new URL('../outputs/browser/shade-data.mjs',import.meta.url))).digest('hex'),cases};
fs.writeFileSync(new URL('../analysis/residual_palette_audit.json',import.meta.url),JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify(report));
