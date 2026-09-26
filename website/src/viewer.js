import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { stepPosition } from './interiorNavigation.js';
import { prepareInteriorAppearance, createFixtureLighting } from './interiorAppearance.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { SSAOPass } from 'three/addons/postprocessing/SSAOPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

export async function createViewer(container, progress, onViewChange = () => {}, initialOption = '1') {
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.75));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const scene = new THREE.Scene();
  // A panoramic daylight sky moves naturally with the orbit camera.
  const skyCanvas=document.createElement('canvas');skyCanvas.width=2048;skyCanvas.height=1024;
  const skyContext=skyCanvas.getContext('2d');
  const skyGradient=skyContext.createLinearGradient(0,0,0,1024);
  skyGradient.addColorStop(0,'#6b9fd0');skyGradient.addColorStop(.36,'#9fc8e8');
  skyGradient.addColorStop(.5,'#cbdfee');skyGradient.addColorStop(1,'#e1e6df');
  skyContext.fillStyle=skyGradient;skyContext.fillRect(0,0,2048,1024);
  for(const [x,y,size] of [[140,478,78],[430,465,100],[730,480,80],[1030,469,110],[1330,482,85],[1620,468,105],[1900,480,75]]){
    for(let puff=0;puff<8;puff++){
      const cx=x+(puff-3.5)*size*.3,cy=y+Math.sin(puff*2.3+x)*size*.13;
      skyContext.save();skyContext.translate(cx,cy);skyContext.scale(1,.34);
      const cloud=skyContext.createRadialGradient(0,0,0,0,0,size*.65);
      cloud.addColorStop(0,'rgba(255,255,255,.7)');cloud.addColorStop(.45,'rgba(255,255,255,.45)');cloud.addColorStop(1,'rgba(255,255,255,0)');
      skyContext.fillStyle=cloud;skyContext.fillRect(-size,-size,size*2,size*2);skyContext.restore();
    }
  }
  const skyTexture=new THREE.CanvasTexture(skyCanvas);skyTexture.colorSpace=THREE.SRGBColorSpace;
  skyTexture.mapping=THREE.EquirectangularReflectionMapping;scene.background=skyTexture;
  const camera = new THREE.PerspectiveCamera(42, 1, .5, 1000);
  camera.layers.enable(1); // Glazing remains visible in the color/transmission pass.
  const env = new RoomEnvironment(); const pmrem = new THREE.PMREMGenerator(renderer);
  const environment = pmrem.fromScene(env, .04); scene.environment = environment.texture; scene.environmentIntensity = .55;
  env.dispose(); pmrem.dispose();
  const daylight = new THREE.HemisphereLight(0xf4f7ef, 0x737c61, 2.1); scene.add(daylight);
  const sun = new THREE.DirectionalLight(0xfff9ec, 3.2); sun.position.set(-25, 95, 65); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -100, right: 100, top: 100, bottom: -100, near: 1, far: 250 });
  sun.shadow.bias = -.0003; sun.shadow.normalBias = .08; sun.target.position.set(33,0,-10); scene.add(sun, sun.target);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(1800,1800),new THREE.MeshBasicMaterial({color:0xc3cdbb})); floor.rotation.x=-Math.PI/2;floor.position.y=-.19;scene.add(floor);
  scene.fog=new THREE.Fog('#cbdfee',190,650);
  let gltf;
  const modelCache = new Map();
  let optionRequest = 0;
  async function getModel(option) {
    if (!modelCache.has(option)) {
      const pending = new GLTFLoader().loadAsync(`/media/option${option}/ondrick.glb`, e => progress(e.lengthComputable ? `Loading option ${option} · ${Math.min(99,Math.round(e.loaded/e.total*100))}%` : `Loading option ${option} · ${(e.loaded/1024/1024).toFixed(1)} MB`)).then(model => {
        prepareInteriorAppearance(model.scene, renderer); return model;
      }).catch(error => { modelCache.delete(option); throw error; });
      modelCache.set(option, pending);
    }
    return modelCache.get(option);
  }
  try { gltf = await getModel(initialOption); }
  catch (error) { renderer.dispose(); environment.dispose(); skyTexture.dispose(); floor.geometry.dispose(); floor.material.dispose(); throw error; }
  scene.add(gltf.scene);
  const navigationResponse = await fetch(`/media/option${initialOption}/interiorNavigation.json`);
  if (!navigationResponse.ok) throw new Error('Interior navigation could not load');
  const navigation = await navigationResponse.json();
  const setFixtureUnit = createFixtureLighting(scene, navigation);
  const composer = new EffectComposer(renderer);
  composer.renderTarget1.samples = composer.renderTarget2.samples = Math.min(4,renderer.capabilities.maxSamples);
  composer.addPass(new RenderPass(scene,camera));
  const contactShadows = new SSAOPass(scene,camera,512,512,16);
  contactShadows.kernelRadius = .65; contactShadows.minDistance = .0001; contactShadows.maxDistance = .012;
  // SSAO renders opaque normal/depth surfaces. Exclude glazing from that
  // pass so it cannot darken or hide the view through the windows.
  const renderContactShadows = contactShadows.render.bind(contactShadows);
  contactShadows.render = (...args) => {
    const layerMask = camera.layers.mask;
    camera.layers.disable(1);
    try { renderContactShadows(...args); }
    finally { camera.layers.mask = layerMask; }
  };
  composer.addPass(contactShadows); composer.addPass(new OutputPass());
  renderer.shadowMap.autoUpdate = false; renderer.shadowMap.needsUpdate = true;
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping=true;controls.dampingFactor=.075;controls.minDistance=25;controls.maxDistance=240;controls.maxPolarAngle=Math.PI/2-.015;controls.minPolarAngle=.05;
  controls.screenSpacePanning=false;controls.zoomSpeed=.7;controls.rotateSpeed=.6;
  const presets={entrance:{position:[-20,17,39],target:[29,3,-5]},service:{position:[33,20,85],target:[33,3,-5]},aerial:{position:[130,155,145],target:[40,0,-11]}};
  Object.assign(presets, navigation.viewpoints);
  let transition=null, frame=0,visible=true, interior=false, currentView='entrance', yaw=0, pitch=0, lastTime=0;
  const held = new Set(); let pointer=null;
  const walkButtons = document.querySelectorAll('[data-walk]');
  const canvas = renderer.domElement;
  function stopWalking(){held.clear();pointer=null;lastTime=0;}
  function orient(){camera.rotation.set(pitch,yaw,0,'YXZ');}
  function applyWalk(time){
    const dt=Math.min(.05,Math.max(0,(time-lastTime)/1000));lastTime=time;
    const forward=Number(held.has('forward'))-Number(held.has('backward'));
    const right=Number(held.has('right'))-Number(held.has('left'));
    if(!forward&&!right)return;
    const speed=2.2*dt/Math.max(1,Math.hypot(forward,right));
    const dx=(-Math.sin(yaw)*forward+Math.cos(yaw)*right)*speed;
    const dz=(-Math.cos(yaw)*forward-Math.sin(yaw)*right)*speed;
    const next=stepPosition([camera.position.x,camera.position.z],dx,dz,presets[currentView].unit,navigation.colliders);
    camera.position.x=next[0];camera.position.z=next[1];
  }
  canvas.addEventListener('pointerdown',event=>{
    if(!interior||pointer!==null||event.button!==0)return;
    canvas.focus({preventScroll:true});pointer={id:event.pointerId,x:event.clientX,y:event.clientY};canvas.setPointerCapture(event.pointerId);
  });
  canvas.addEventListener('pointermove',event=>{
    if(!interior||!pointer||pointer.id!==event.pointerId)return;
    yaw-=(event.clientX-pointer.x)*.004;pitch=THREE.MathUtils.clamp(pitch-(event.clientY-pointer.y)*.004,-1.35,1.35);
    pointer.x=event.clientX;pointer.y=event.clientY;orient();request();
  });
  for(const type of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(type,()=>{pointer=null;});
  const walkKeys={w:'forward',s:'backward',a:'left',d:'right'};
  canvas.addEventListener('keyup',event=>{const direction=walkKeys[event.key.toLowerCase()];if(direction)held.delete(direction);});
  canvas.addEventListener('blur',stopWalking);window.addEventListener('blur',stopWalking);
  document.addEventListener('visibilitychange',()=>{if(document.hidden)stopWalking();});
  walkButtons.forEach(button=>{
    button.addEventListener('pointerdown',event=>{if(!interior)return;event.preventDefault();button.setPointerCapture(event.pointerId);held.add(button.dataset.walk);lastTime=performance.now();request();});
    for(const type of ['pointerup','pointercancel','lostpointercapture'])button.addEventListener(type,()=>held.delete(button.dataset.walk));
    button.addEventListener('click',event=>{if(interior){held.add(button.dataset.walk);lastTime=performance.now();applyWalk(lastTime+50);held.delete(button.dataset.walk);request();}});
  });
  const reduced=window.matchMedia('(prefers-reduced-motion: reduce)');
  function setView(name){
    if(name==='reset')name=currentView;
    const p=presets[name]||presets.entrance;name=presets[name]?name:'entrance';
    const wasInside=interior;interior=Boolean(p.unit);currentView=name;stopWalking();
    controls.enabled=!interior;setFixtureUnit(p.unit);
    daylight.intensity=interior ? .55 : 2.1;
    sun.intensity=interior ? .6 : 3.2;
    scene.environmentIntensity=interior ? .22 : .55;
    renderer.toneMappingExposure=interior?1:1.05;
    camera.near=interior ? .08 : .5;camera.far=interior?100:1000;
    renderer.shadowMap.needsUpdate=true;
    document.querySelector('#walk-controls').hidden=!interior;
    container.dataset.mode=interior?'interior':'exterior';
    const target=new THREE.Vector3(...p.target),pos=new THREE.Vector3(...p.position);
    if(interior||wasInside||reduced.matches){
      transition=null;camera.position.copy(pos);controls.target.copy(target);
      if(interior){camera.lookAt(target);const euler=new THREE.Euler().setFromQuaternion(camera.quaternion,'YXZ');yaw=euler.y;pitch=euler.x;orient();}
      else controls.update();
    }else transition={start:performance.now(),from:camera.position.clone(),targetFrom:controls.target.clone(),pos,target};
    resize();onViewChange(name,interior);request();
  }
  function draw(time){frame=0;if(!visible||document.hidden)return;
    if(transition){let t=Math.min(1,(time-transition.start)/850);let s=t*t*(3-2*t);camera.position.lerpVectors(transition.from,transition.pos,s);controls.target.lerpVectors(transition.targetFrom,transition.target,s);if(t===1)transition=null;}
    if(interior)applyWalk(time);
    const changed=interior?false:controls.update(); if(interior)composer.render();else renderer.render(scene,camera);if(changed||transition||(interior&&held.size))request();
  }
  function request(){if(!frame&&visible&&!document.hidden)frame=requestAnimationFrame(draw);}
  controls.addEventListener('change',request);controls.addEventListener('start',()=>{transition=null;});
  function resize(){const width=container.clientWidth,height=container.clientHeight;camera.aspect=width/Math.max(height,1);camera.fov=THREE.MathUtils.radToDeg(2*Math.atan(Math.tan(THREE.MathUtils.degToRad(interior?35:21))*Math.max(1,(interior?1:1.6)/camera.aspect)));camera.updateProjectionMatrix();renderer.setSize(width,height,false);composer.setSize(width,height);
    contactShadows.ssaoMaterial.uniforms.cameraNear.value=camera.near;
    contactShadows.ssaoMaterial.uniforms.cameraFar.value=camera.far;
    contactShadows.setSize(Math.round(width*renderer.getPixelRatio()),Math.round(height*renderer.getPixelRatio()));request();}
  const observer=new ResizeObserver(resize);observer.observe(container);
  const intersection=new IntersectionObserver(entries=>{visible=entries[0].isIntersecting;if(visible)request();},{rootMargin:'150px'});intersection.observe(container);
  document.addEventListener('visibilitychange',request);
  renderer.domElement.tabIndex=0;renderer.domElement.setAttribute('aria-label','3D building. Outside: drag to orbit, scroll to zoom. Inside: drag or arrow keys to look, W A S D to walk.');
  renderer.domElement.addEventListener('keydown',event=>{
    if(interior){
      const direction=walkKeys[event.key.toLowerCase()];
      if(direction){event.preventDefault();if(!held.size)lastTime=performance.now();held.add(direction);request();return;}
      if(event.key==='ArrowLeft')yaw+=.12;else if(event.key==='ArrowRight')yaw-=.12;
      else if(event.key==='ArrowUp')pitch=Math.min(1.35,pitch+.1);else if(event.key==='ArrowDown')pitch=Math.max(-1.35,pitch-.1);else return;
      event.preventDefault();orient();request();return;
    }
    const offset=camera.position.clone().sub(controls.target);const spherical=new THREE.Spherical().setFromVector3(offset);
    if(event.key==='ArrowLeft')spherical.theta-=.1;else if(event.key==='ArrowRight')spherical.theta+=.1;else if(event.key==='ArrowUp')spherical.phi-=.08;else if(event.key==='ArrowDown')spherical.phi+=.08;else if(event.key==='+'||event.key==='=')spherical.radius*=.9;else if(event.key==='-')spherical.radius*=1.1;else return;
    event.preventDefault();transition=null;spherical.phi=THREE.MathUtils.clamp(spherical.phi,controls.minPolarAngle,controls.maxPolarAngle);spherical.radius=THREE.MathUtils.clamp(spherical.radius,controls.minDistance,controls.maxDistance);camera.position.copy(controls.target).add(new THREE.Vector3().setFromSpherical(spherical));controls.update();request();
  });
  renderer.domElement.addEventListener('webglcontextlost',event=>{event.preventDefault();progress('3D graphics interrupted. Reload the page to try again.');const notice=document.createElement('p');notice.className='viewer-start';notice.setAttribute('role','alert');notice.textContent='3D graphics interrupted. Reload the page to try again.';container.append(notice);});
  camera.position.set(...presets.entrance.position);controls.target.set(...presets.entrance.target);controls.update();
  async function setOption(option) {
    const requestId = ++optionRequest;
    const model = await getModel(option);
    if (requestId !== optionRequest) return;
    scene.remove(gltf.scene); gltf = model; scene.add(gltf.scene);
    renderer.shadowMap.needsUpdate = true; request();
    progress(`Option ${option} ready`);
  }
  container.replaceChildren(renderer.domElement);resize();request();return {setView, setOption};
}
