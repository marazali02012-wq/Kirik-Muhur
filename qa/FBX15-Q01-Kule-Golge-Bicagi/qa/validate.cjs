const fs=require('node:fs'),p=require('node:path'),assert=require('node:assert/strict'),v=require('../../forge-f01-speed-study/local-live/full-lab/node_modules/gltf-validator');
(async()=>{const f=p.join(__dirname,'../3d/kule-golge-bicagi.glb'),b=fs.readFileSync(f),d=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)));
const triangles=d.meshes.flatMap(m=>m.primitives).reduce((sum,t)=>sum+d.accessors[t.indices??t.attributes.POSITION].count/3,0);
const a=await v.validateBytes(b);assert.equal(a.issues.numErrors+a.issues.numWarnings,0);assert(d.animations.length>0);assert(d.animations[0].channels.length>0);
const s={triangles,meshCount:d.meshes.length,nodes:d.nodes.length,animations:d.animations.map(x=>({name:x.name,channels:x.channels.length})),issues:a.issues};
fs.writeFileSync(p.join(__dirname,'khronos.json'),JSON.stringify(s,null,2));console.log(JSON.stringify(s));})().catch(e=>{console.error(e);process.exitCode=1;});
