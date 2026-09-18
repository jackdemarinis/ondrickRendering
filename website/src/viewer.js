import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

export async function createViewer(container, progress) {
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
  const camera = new THREE.PerspectiveCamera(42, 1, .2, 1000);
  const env = new RoomEnvironment(); const pmrem = new THREE.PMREMGenerator(renderer);
  const environment = pmrem.fromScene(env, .04); scene.environment = environment.texture; scene.environmentIntensity = .55;
  env.dispose(); pmrem.dispose();
  scene.add(new THREE.HemisphereLight(0xf4f7ef, 0x737c61, 2.1));
  const sun = new THREE.DirectionalLight(0xfff9ec, 3.2); sun.position.set(-25, 95, 65); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -100, right: 100, top: 100, bottom: -100, near: 1, far: 250 });
  sun.shadow.bias = -.0003; sun.shadow.normalBias = .08; sun.target.position.set(33,0,-10); scene.add(sun, sun.target);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(1800,1800),new THREE.MeshBasicMaterial({color:0xc3cdbb})); floor.rotation.x=-Math.PI/2;floor.position.y=-.19;scene.add(floor);
  scene.fog=new THREE.Fog('#cbdfee',190,650);
  let gltf;
  try { gltf = await new GLTFLoader().loadAsync('/media/ondrick.glb', e => progress(e.lengthComputable ? `Loading model · ${Math.min(99,Math.round(e.loaded/e.total*100))}%` : `Loading model · ${(e.loaded/1024/1024).toFixed(1)} MB`)); }
  catch (error) { renderer.dispose(); environment.dispose(); skyTexture.dispose(); floor.geometry.dispose(); floor.material.dispose(); throw error; }
  gltf.scene.traverse(o => { if(o.isMesh){o.castShadow=!/grass|gravel|pavement|paved|marking|striping/i.test(o.name);o.receiveShadow=true; if(o.material){o.material.side=THREE.DoubleSide;}} });
  scene.add(gltf.scene);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping=true;controls.dampingFactor=.075;controls.minDistance=25;controls.maxDistance=240;controls.maxPolarAngle=Math.PI/2-.015;controls.minPolarAngle=.05;
  controls.screenSpacePanning=false;controls.zoomSpeed=.7;controls.rotateSpeed=.6;
  const presets={entrance:{position:[-20,17,39],target:[29,3,-5]},service:{position:[33,20,85],target:[33,3,-5]},aerial:{position:[130,155,145],target:[40,0,-11]}};
  let transition=null, frame=0,visible=true;
  const reduced=window.matchMedia('(prefers-reduced-motion: reduce)');
  function setView(name){const p=presets[name]||presets.entrance; const target=new THREE.Vector3(...p.target),pos=new THREE.Vector3(...p.position); if(reduced.matches){camera.position.copy(pos);controls.target.copy(target);transition=null;controls.update();}else{transition={start:performance.now(),from:camera.position.clone(),targetFrom:controls.target.clone(),pos,target};}request();}
  function draw(time){frame=0;if(!visible||document.hidden)return;
    if(transition){let t=Math.min(1,(time-transition.start)/850);let s=t*t*(3-2*t);camera.position.lerpVectors(transition.from,transition.pos,s);controls.target.lerpVectors(transition.targetFrom,transition.target,s);if(t===1)transition=null;}
    const changed=controls.update(); renderer.render(scene,camera);if(changed||transition)request();
  }
  function request(){if(!frame&&visible&&!document.hidden)frame=requestAnimationFrame(draw);}
  controls.addEventListener('change',request);controls.addEventListener('start',()=>{transition=null;});
  function resize(){const width=container.clientWidth,height=container.clientHeight;camera.aspect=width/Math.max(height,1);camera.fov=THREE.MathUtils.radToDeg(2*Math.atan(Math.tan(THREE.MathUtils.degToRad(21))*Math.max(1,1.6/camera.aspect)));camera.updateProjectionMatrix();renderer.setSize(width,height,false);request();}
  const observer=new ResizeObserver(resize);observer.observe(container);
  const intersection=new IntersectionObserver(entries=>{visible=entries[0].isIntersecting;if(visible)request();},{rootMargin:'150px'});intersection.observe(container);
  document.addEventListener('visibilitychange',request);
  renderer.domElement.tabIndex=0;renderer.domElement.setAttribute('aria-label','3D building. Drag to orbit, scroll to zoom. Arrow keys rotate, plus and minus zoom.');
  renderer.domElement.addEventListener('keydown',event=>{
    const offset=camera.position.clone().sub(controls.target);const spherical=new THREE.Spherical().setFromVector3(offset);
    if(event.key==='ArrowLeft')spherical.theta-=.1;else if(event.key==='ArrowRight')spherical.theta+=.1;else if(event.key==='ArrowUp')spherical.phi-=.08;else if(event.key==='ArrowDown')spherical.phi+=.08;else if(event.key==='+'||event.key==='=')spherical.radius*=.9;else if(event.key==='-')spherical.radius*=1.1;else return;
    event.preventDefault();transition=null;spherical.phi=THREE.MathUtils.clamp(spherical.phi,controls.minPolarAngle,controls.maxPolarAngle);spherical.radius=THREE.MathUtils.clamp(spherical.radius,controls.minDistance,controls.maxDistance);camera.position.copy(controls.target).add(new THREE.Vector3().setFromSpherical(spherical));controls.update();request();
  });
  renderer.domElement.addEventListener('webglcontextlost',event=>{event.preventDefault();progress('3D graphics interrupted. Reload the page to try again.');const notice=document.createElement('p');notice.className='viewer-start';notice.setAttribute('role','alert');notice.textContent='3D graphics interrupted. Reload the page to try again.';container.append(notice);});
  camera.position.set(...presets.entrance.position);controls.target.set(...presets.entrance.target);controls.update();
  container.replaceChildren(renderer.domElement);resize();request();return {setView};
}
