/** Real Three.js GLB/morph tests and fallback lifecycle; no browser/audio mocks
 * are used for the actual geometry and animation-controller assertions. */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {GLTFLoader} from './static/vendor/three/GLTFLoader.js';
import {LumaAnimator,sampleEnvelope,wantsLuma,audioCuePath,canArticulate,createLumaScene} from './static/luma3d.js';

const bytes=fs.readFileSync(new URL('./static/assets/models/luma.glb',import.meta.url));
const gltf=await new GLTFLoader().parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),'');
const actor=new LumaAnimator();actor.bind(gltf.scene);
assert.equal(actor.mouthMorphs.length,1,'actual GLB has MouthOpen');
assert.equal(actor.blinkMorphs.length,2,'actual GLB has both Blink shapes');
for(const name of ['Head','Body','WingL','WingR','ArmL','ArmR'])assert.ok(actor.nodes[name],name+' suffix normalized');
const mouth=actor.mouthMorphs[0];
actor.setVisible(true,0);
actor.tick({time:1,dt:.1,speaking:true,envelope:1});
assert.ok(mouth.node.morphTargetInfluences[mouth.index]>.8,'real mouth mesh follows speech envelope');
actor.tick({time:1.1,dt:.02,speaking:false,envelope:1});
assert.equal(mouth.node.morphTargetInfluences[mouth.index],0,'pause/end closes actual mouth immediately');
actor.tick({time:.08,dt:.016,speaking:false});
assert.ok(actor.blinkMorphs.every(({node,index})=>node.morphTargetInfluences[index]>.99),'both actual eyelids blink');
const headBase=actor.base.get(actor.nodes.Head).rotation;
actor.tick({time:1.5,dt:.016,speaking:true,envelope:.7});
const wingPose=actor.nodes.WingL.rotation.y;
for(let i=0;i<100;i++)actor.tick({time:1.5,dt:.016,speaking:false});
assert.equal(actor.nodes.WingL.rotation.y,wingPose,'idle motion has no cumulative drift');
actor.tick({time:2,dt:.02,speaking:true,envelope:1,motion:false});
assert.equal(actor.mouth,0,'Motion off stops speech animation');
assert.equal(actor.nodes.Head.rotation.y,headBase.y,'Motion off restores still pose');
actor.tick({time:3,dt:.02,speaking:true,envelope:1,hidden:true});
assert.equal(actor.mouth,0,'hidden tab closes mouth');
actor.setVisible(false);assert.equal(actor.mouth,0,'leaving Luma closes mouth');
actor.dispose();actor.tick({time:4,dt:.1,speaking:true,envelope:1});assert.equal(actor.mouth,0,'disposed actor never animates');

assert.equal(sampleEnvelope([[0,0],[.1,1],[.2,0]],.05),.5);
assert.equal(sampleEnvelope([[0,0],[.1,1],[.2,0]],.2),0);
assert.equal(sampleEnvelope([],1),0);
assert.equal(sampleEnvelope([[0,0],[.1,1]],NaN),0);
assert.equal(wantsLuma({phase:'play',training:true,mentor:'Luma'}),true);
assert.equal(wantsLuma({phase:'play',beat:{speaker:'Pip'}}),false);
assert.equal(wantsLuma({phase:'map',mentor:'Luma'}),false);
const audio={src:'http://localhost:8000/audio/openai/test.mp3',paused:false,ended:false,readyState:4};
assert.equal(audioCuePath(audio,'http://localhost:8000/'),'audio/openai/test.mp3');
const speaking={enabled:true,status:'playing',source:'local'};
assert.equal(canArticulate(speaking,audio),true);
for(const changes of [{enabled:false},{status:'ended'},{status:'blocked'},{source:'browser'}])assert.equal(canArticulate({...speaking,...changes},audio),false);
assert.equal(canArticulate(speaking,{...audio,paused:true}),false);
assert.equal(canArticulate(speaking,{...audio,ended:true}),false);
assert.equal(canArticulate(speaking,audio,{hidden:true}),false);
assert.equal(canArticulate(speaking,audio,{motion:false}),false);
const bank=JSON.parse(fs.readFileSync(new URL('./static/audio/openai/luma-cues.json',import.meta.url)));
assert.equal(bank.method,'audio-envelope');assert.ok(Object.keys(bank.entries).length>=29);
for(const track of Object.values(bank.entries)){
  assert.equal(track.cues[0][1],0);assert.equal(track.cues.at(-1)[1],0);
  assert.equal(sampleEnvelope(track.cues,track.duration+1),0);
}

// A browser with no WebGL must keep its atlas portrait and stop all lifecycle
// callbacks on disposal, rather than making narration or game controls fail.
class Target{
  constructor(){this.events=new Map();this.children=[];this.hidden=false;this.classes=new Set();this.style={};this.dataset={};this.classList={add:name=>this.classes.add(name),remove:name=>this.classes.delete(name)};}
  setAttribute(){}append(child){this.children.push(child);}remove(){this.removed=true;}
  getBoundingClientRect(){return {left:10,top:20,width:300,height:400};}
  addEventListener(type,fn){if(!this.events.has(type))this.events.set(type,new Set());this.events.get(type).add(fn);}
  removeEventListener(type,fn){this.events.get(type)?.delete(fn);}
}
const originals=new Map(['window','document','matchMedia','fetch','requestAnimationFrame','cancelAnimationFrame','devicePixelRatio'].map(key=>[key,Object.getOwnPropertyDescriptor(globalThis,key)]));
try{
  const stage=new Target(),portrait=new Target(),win=new Target(),media=new Target();
  media.matches=false;win.LizaGameState={phase:'play',mentor:'Luma'};
  const doc=new Target();doc.baseURI='http://localhost:8000/';doc.hidden=false;
  doc.getElementById=id=>id==='stage'?stage:id==='mentor-art'?portrait:null;
  doc.createElement=()=>new Target();
  Object.assign(globalThis,{window:win,document:doc,matchMedia:()=>media,fetch:async()=>({ok:false}),requestAnimationFrame:()=>1,cancelAnimationFrame:()=>{},devicePixelRatio:1});
  const runtime=createLumaScene();
  assert.equal(runtime.state.failed,true,'unavailable WebGL produces safe portrait fallback');
  assert.equal(runtime.state.visible,false);
  assert.equal(stage.classes.has('luma3d-visible'),false);
  runtime.dispose();
  assert.ok([...win.events.values()].every(set=>set.size===0),'page listeners removed on dispose');
  assert.ok([...doc.events.values()].every(set=>set.size===0),'document listeners removed on dispose');
}finally{
  for(const [key,descriptor] of originals){if(descriptor)Object.defineProperty(globalThis,key,descriptor);else delete globalThis[key];}
}
console.log('Luma3D tests ok: actual GLB/morphs, suffix mapping, audio timing, pause/mute/end, blink, no drift, reduced motion, hidden/disposed lifecycle, no-WebGL portrait fallback');
