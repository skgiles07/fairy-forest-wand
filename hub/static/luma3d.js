import * as THREE from './vendor/three/three.module.min.js';
import {GLTFLoader} from './vendor/three/GLTFLoader.js';

// Amplitude-driven articulation follows the real local audio clock. This is
// speech-envelope animation, not a phoneme/viseme recognizer or a looping video.
export function sampleEnvelope(cues, seconds) {
  if (!Array.isArray(cues) || !cues.length || !Number.isFinite(seconds)) return 0;
  if (seconds < cues[0][0] || seconds >= cues[cues.length - 1][0]) return 0;
  let low = 0, high = cues.length - 1;
  while (high - low > 1) {
    const middle = (low + high) >> 1;
    if (cues[middle][0] <= seconds) low = middle; else high = middle;
  }
  const [start, a] = cues[low], [end, b] = cues[high];
  const mix = end === start ? 0 : (seconds - start) / (end - start);
  return Math.max(0, Math.min(1, a + (b - a) * mix));
}

export function wantsLuma(game) {
  if (!game || game.phase !== 'play') return false;
  const speaker = String(game.beat?.speaker || game.mentor || '').trim();
  return /^luma(?:\b|$)/i.test(speaker) || Boolean(game.training && !speaker);
}

export function audioCuePath(audio, baseURI) {
  try { return new URL(audio.currentSrc || audio.src, baseURI).pathname.replace(/^\//, ''); }
  catch (_) { return ''; }
}

export function canArticulate(narration, audio, {visible=true, motion=true, hidden=false}={}) {
  return Boolean(visible && motion && !hidden && narration?.enabled && narration.status === 'playing'
    && narration.source === 'local' && audio && !audio.paused && !audio.ended && audio.readyState >= 2);
}

export class LumaAnimator {
  constructor() {
    this.model = null; this.nodes = {}; this.base = new Map(); this.mouthMorphs = []; this.blinkMorphs = [];
    this.mouth = 0; this.blink = 0; this.visible = false; this.greetingAt = 0; this.disposed = false;
  }
  bind(model) {
    this.model = model;
    model.traverse(node => {
      this.nodes[node.name] = node;
      this.nodes[node.name.replace(/\.?\d+$/, '')] = node;
      this.base.set(node, {position:node.position.clone(), rotation:node.rotation.clone(), scale:node.scale.clone()});
      const dictionary=node.morphTargetDictionary || {};
      if (Number.isInteger(dictionary.MouthOpen)) this.mouthMorphs.push({node,index:dictionary.MouthOpen});
      if (Number.isInteger(dictionary.Blink)) this.blinkMorphs.push({node,index:dictionary.Blink});
    });
    this.close();
  }
  setVisible(value, now=0) {
    if (value && !this.visible) this.greetingAt=now;
    this.visible=Boolean(value);
    if (!this.visible) this.close();
  }
  morph(list, value) { for (const {node,index} of list) node.morphTargetInfluences[index]=value; }
  close() {
    this.mouth=0;this.blink=0;
    this.morph(this.mouthMorphs,0);this.morph(this.blinkMorphs,0);
    const jaw=this.nodes.MouthJaw;
    if(jaw && this.base.has(jaw))jaw.rotation.copy(this.base.get(jaw).rotation);
  }
  restore() {
    for(const [node,base] of this.base){node.position.copy(base.position);node.rotation.copy(base.rotation);node.scale.copy(base.scale);}
    this.close();
  }
  tick({time=0,dt=1/60,motion=true,hidden=false,speaking=false,envelope=0}={}) {
    if(this.disposed || !this.model)return;
    if(!this.visible || hidden || !motion){this.restore();return;}
    // Always derive offsets from bind pose; animations never accumulate drift.
    for(const [node,base] of this.base){node.position.copy(base.position);node.rotation.copy(base.rotation);node.scale.copy(base.scale);}
    const rootBase=this.base.get(this.model);
    this.model.position.y=rootBase.position.y+Math.sin(time*1.6)*.022;
    const head=this.nodes.Head;
    if(head){head.rotation.y+=Math.sin(time*.65)*.035;head.rotation.z+=Math.sin(time*.9)*.018;}
    const body=this.nodes.Body;
    if(body)body.rotation.z+=Math.sin(time*.85)*.008;
    for(const [name,direction] of [['WingL',1],['WingR',-1]]){
      const wing=this.nodes[name];
      if(wing){const axis=wing.userData?.flapAxis || 'y';wing.rotation[axis]+=direction*Math.sin(time*6)*.10;}
    }
    const greeting=Math.max(0,1-(time-this.greetingAt)/2.2);
    const arm=this.nodes.ArmR || this.nodes.ArmL;
    if(arm && greeting>0){arm.rotation.z+=Math.sin((time-this.greetingAt)*9)*.13*greeting;}
    // Deterministic quiet blink, not rapid flickering. Morphs avoid axis ambiguity.
    const blinkPhase=time%4.9;
    this.blink=blinkPhase<.16?Math.sin(blinkPhase/.16*Math.PI):0;
    this.morph(this.blinkMorphs,this.blink);
    const target=speaking?Math.max(0,Math.min(1,envelope)):0;
    this.mouth=speaking?this.mouth+(target-this.mouth)*(1-Math.exp(-Math.min(dt,.1)*24)):0;
    this.morph(this.mouthMorphs,this.mouth);
    if(!this.mouthMorphs.length && this.nodes.MouthJaw){
      const jaw=this.nodes.MouthJaw;
      jaw.rotation.x=this.base.get(jaw).rotation.x+this.mouth*.35;
    }
  }
  dispose(){this.restore();this.disposed=true;this.visible=false;}
}

export function createLumaScene() {
  const stage=document.getElementById('stage'), portrait=document.getElementById('mentor-art');
  if(!stage || !portrait)return null;
  const layer=document.createElement('div');layer.id='luma3d-layer';layer.setAttribute('aria-hidden','true');stage.append(layer);
  const preference=matchMedia('(prefers-reduced-motion: reduce)');
  const actor=new LumaAnimator();
  let game=window.LizaGameState || null, renderer=null, scene=null, camera=null, model=null;
  let loaded=false, failed=false, loading=false, contextLost=false, frame=null, lastFrame=0, frames=0;
  let visible=false, speaking=false, disposed=false, pageAway=false, cues={}, cueFile='', error='';
  let cameraHeight=4, center=new THREE.Vector3(), size=new THREE.Vector3();
  const cleanups=[];
  function listen(target,type,handler){target.addEventListener(type,handler);cleanups.push(()=>target.removeEventListener(type,handler));}
  function allowed(){
    if(window.QuestMotion)return Boolean(window.QuestMotion.state.enabled);
    let saved=null;try{saved=localStorage.getItem('liza-motion');}catch(_){}
    return saved===null?!preference.matches:saved==='true';
  }
  function diagnostics(){return Object.freeze({loaded,visible,animated:visible&&allowed()&&!document.hidden&&!pageAway,
    speaking,mouth:actor.mouth,blink:actor.blink,cueFile,cuesLoaded:Object.keys(cues).length,frames,
    renderer:'three-webgl',lipSync:actor.mouthMorphs.length?'audio-envelope-morph':'audio-envelope-jaw',
    model:'assets/models/luma.glb',error,failed,nodes:Object.keys(actor.nodes)});}
  function hide(){visible=false;speaking=false;actor.setVisible(false);layer.dataset.mouth='0';layer.dataset.mouthMorph='0';stage.classList.remove('luma3d-visible');layer.hidden=true;}
  function fail(message){error=message;failed=true;hide();if(frame!==null)cancelAnimationFrame(frame);frame=null;}
  function resize(){
    if(!renderer || !camera)return;
    const rect=portrait.getBoundingClientRect(), parent=stage.getBoundingClientRect();
    const width=Math.max(1,rect.width);
    let top=rect.top-parent.top,bottom=top+rect.height;
    // The hall's signal strip and story frame vary with screen size and text.
    // Fit the actual model between their measured edges, rather than overlap
    // either one with a guessed viewport offset.
    if(game?.training){
      const signals=document.getElementById('training-status');
      const story=document.querySelector('.story-frame');
      if(signals && !signals.hidden){const bounds=signals.getBoundingClientRect();top=Math.max(top,bounds.top+bounds.height-parent.top+8);}
      if(story){const bounds=story.getBoundingClientRect();bottom=Math.min(bottom,bounds.top-parent.top-12);}
    }
    const height=Math.max(1,bottom-top);
    Object.assign(layer.style,{left:(rect.left-parent.left)+'px',top:top+'px',width:width+'px',height:height+'px'});
    renderer.setSize(width,height,false);
    const aspect=width/height;
    cameraHeight=Math.max(size.y*1.12,size.x/aspect*1.12,1);
    camera.left=-cameraHeight*aspect/2;camera.right=cameraHeight*aspect/2;
    camera.top=cameraHeight/2;camera.bottom=-cameraHeight/2;
    camera.position.set(center.x,center.y,center.z+Math.max(size.z*2,8));
    camera.lookAt(center);camera.updateProjectionMatrix();
    if(model && visible)renderer.render(scene,camera);
  }
  function tick(timestamp){
    frame=null;
    if(!loaded || failed || disposed || pageAway || !wantsLuma(game) || document.hidden || contextLost){actor.close();speaking=false;return;}
    const now=timestamp/1000,dt=lastFrame?Math.max(0,(timestamp-lastFrame)/1000):1/60;lastFrame=timestamp;
    const audio=document.getElementById('story-audio'), narration=window.Narration?.state;
    cueFile=audio?audioCuePath(audio,document.baseURI):'';
    const track=cues[cueFile];
    speaking=Boolean(track && canArticulate(narration,audio,{visible,motion:allowed(),hidden:document.hidden}));
    const envelope=speaking?sampleEnvelope(track.cues,audio.currentTime):0;
    actor.tick({time:now,dt,motion:allowed(),hidden:document.hidden,speaking,envelope});
    renderer.render(scene,camera);frames++;
    layer.dataset.mouth=actor.mouth.toFixed(3);layer.dataset.audioTime=String(audio?.currentTime || 0);
    layer.dataset.speaking=String(speaking);layer.dataset.frames=String(frames);
    const morph=actor.mouthMorphs[0];
    layer.dataset.mouthMorph=String(morph?morph.node.morphTargetInfluences[morph.index]:0);
    if(allowed())frame=requestAnimationFrame(tick);
  }
  function schedule(){if(frame===null && loaded && visible && !document.hidden && !pageAway && !disposed)frame=requestAnimationFrame(tick);}
  function init(){
    if(loaded || loading || failed || disposed)return;
    loading=true;
    try{
      renderer=new THREE.WebGLRenderer({alpha:true,antialias:true,powerPreference:'low-power'});
      renderer.setPixelRatio(Math.min(devicePixelRatio || 1,1.75));
      renderer.setClearColor(0x000000,0);renderer.outputColorSpace=THREE.SRGBColorSpace;
      renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.2;
      renderer.domElement.id='luma3d-canvas';renderer.domElement.setAttribute('aria-hidden','true');
      layer.append(renderer.domElement);
      listen(renderer.domElement,'webglcontextlost',event=>{event.preventDefault();contextLost=true;hide();});
      listen(renderer.domElement,'webglcontextrestored',()=>{contextLost=false;update();});
      scene=new THREE.Scene();camera=new THREE.OrthographicCamera(-2,2,2,-2,.01,100);
      scene.add(new THREE.HemisphereLight(0xe6f8ff,0x697468,2.4));
      const key=new THREE.DirectionalLight(0xfff0d7,3.2);key.position.set(3,5,5);scene.add(key);
      const fill=new THREE.DirectionalLight(0x8bdaee,1.5);fill.position.set(-4,2,3);scene.add(fill);
      const rim=new THREE.DirectionalLight(0xc5a6ff,2.6);rim.position.set(0,4,-3);scene.add(rim);
      new GLTFLoader().load('assets/models/luma.glb',gltf=>{
        if(disposed)return;
        model=gltf.scene;scene.add(model);actor.bind(model);
        const box=new THREE.Box3().setFromObject(model);box.getCenter(center);box.getSize(size);
        if(!Number.isFinite(size.y) || size.y<=0){fail('Luma model has no visible bounds');return;}
        loaded=true;loading=false;resize();update();
      },undefined,()=>{loading=false;fail('Luma model unavailable; showing story portrait');});
    }catch(_){loading=false;fail('3D rendering unavailable; showing story portrait');}
  }
  function update(){
    if(disposed || pageAway || failed || !wantsLuma(game) || document.hidden || contextLost){hide();return;}
    if(!loaded){init();return;}
    visible=true;layer.hidden=false;stage.classList.add('luma3d-visible');
    actor.setVisible(true,performance.now()/1000);resize();schedule();
  }
  function playbackChanged(){
    const audio=document.getElementById('story-audio');
    if(!canArticulate(window.Narration?.state,audio,{visible,motion:allowed(),hidden:document.hidden})){
      actor.close();speaking=false;layer.dataset.mouth='0';layer.dataset.mouthMorph='0';if(renderer && loaded && visible)renderer.render(scene,camera);
    }
    schedule();
  }
  function dispose(){
    disposed=true;hide();actor.dispose();
    if(frame!==null)cancelAnimationFrame(frame);frame=null;
    observer?.disconnect();
    for(const cleanup of cleanups)cleanup();
    if(model)model.traverse(node=>{node.geometry?.dispose();const materials=Array.isArray(node.material)?node.material:[node.material];for(const material of materials)material?.dispose();});
    renderer?.dispose();layer.remove();
  }
  const observer=typeof ResizeObserver==='function'?new ResizeObserver(resize):null;
  observer?.observe(portrait);observer?.observe(stage);
  listen(window,'resize',resize);
  listen(window,'game-state',event=>{game=event.detail;update();});
  listen(window,'narration-state',playbackChanged);
  listen(document,'change',event=>{if(event.target.id==='motion-toggle'){actor.restore();update();}});
  listen(document,'visibilitychange',()=>{if(document.hidden){if(frame!==null)cancelAnimationFrame(frame);frame=null;}update();});
  if(preference.addEventListener)listen(preference,'change',()=>{actor.restore();update();});
  listen(window,'pagehide',event=>{pageAway=true;if(event.persisted){hide();if(frame!==null)cancelAnimationFrame(frame);frame=null;}else dispose();});
  listen(window,'pageshow',()=>{pageAway=false;lastFrame=0;update();});
  fetch('audio/openai/luma-cues.json',{cache:'no-cache'}).then(response=>response.ok?response.json():null).then(bank=>{
    if(disposed)return;
    if(bank?.version===1 && bank.method==='audio-envelope' && bank.entries){cues=bank.entries;schedule();}
  }).catch(()=>{/* A missing envelope keeps the mouth closed; idle pose still works. */});
  window.QuestLuma3D=Object.freeze({get state(){return diagnostics();}});
  update();
  return {dispose,get state(){return diagnostics();}};
}

if(typeof window!=='undefined' && typeof document!=='undefined')createLumaScene();
