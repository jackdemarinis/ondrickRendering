import * as THREE from 'three';

// These finishes and fixture output are illustrative. Geometry and fixture XY
// positions come from the exported CAD-based model, in metres.
export function prepareInteriorAppearance(model, renderer) {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 512;
  const context = canvas.getContext('2d');
  const pixels = context.createImageData(512, 512);
  let seed = 672;
  const random = () => ((seed = (1664525 * seed + 1013904223) >>> 0) / 4294967296);
  const octaves = [4,8,16,64].map(size=>({size,values:Float32Array.from({length:size*size},random)}));
  const smooth = t=>t*t*(3-2*t);
  const noise = (x,y,{size,values})=>{
    const u=x/512*size,v=y/512*size,ix=Math.floor(u),iy=Math.floor(v);
    const a=smooth(u-ix),b=smooth(v-iy);
    const sample=(dx,dy)=>values[((iy+dy)%size)*size+(ix+dx)%size];
    return THREE.MathUtils.lerp(THREE.MathUtils.lerp(sample(0,0),sample(1,0),a),THREE.MathUtils.lerp(sample(0,1),sample(1,1),a),b)-.5;
  };
  for (let y = 0; y < 512; y++) for (let x = 0; x < 512; x++) {
    // Seamless, low-contrast aggregate/trowel variation; four metres per repeat.
    const mottle = octaves.reduce((sum,octave,index)=>sum+noise(x,y,octave)*[8,5,3,2][index],0)+(random()-.5)*3;
    const offset = (y*512+x)*4;
    pixels.data.set([204+mottle,205+mottle,201+mottle,255],offset);
  }
  context.putImageData(pixels,0,0);
  const colorMap = new THREE.CanvasTexture(canvas);
  colorMap.colorSpace = THREE.SRGBColorSpace;
  colorMap.wrapS = colorMap.wrapT = THREE.RepeatWrapping;
  colorMap.anisotropy = Math.min(8,renderer.capabilities.getMaxAnisotropy());
  const reliefMap = colorMap.clone(); reliefMap.colorSpace = THREE.NoColorSpace;
  model.traverse(object => {
    if (!object.isMesh) return;
    object.castShadow = !/grass|gravel|pavement|paved|marking|striping/i.test(object.name);
    object.receiveShadow = true;
    if (/glaz|glass/i.test(object.name)) {
      // Clear panes must not cast solid shadows or occlude contact shadows.
      object.castShadow = false;
      object.receiveShadow = false;
      object.layers.set(1);
    }
    const materials = Array.isArray(object.material) ? object.material : [object.material];
    for (const material of materials) {
      // The liner faces down and the exterior roof faces up. Never draw their
      // backs through one another at a distant aerial camera position.
      material.side = /interior|Standing.seam.galvanized/i.test(object.name)
        ? THREE.FrontSide : THREE.DoubleSide;
      material.shadowSide = THREE.DoubleSide;
      if (/interiorConcrete/i.test(object.name)) {
        material.color.setRGB(.32,.33,.31);
        material.roughness = .4; material.metalness = 0;
        material.map = colorMap; material.bumpMap = reliefMap;
        material.bumpScale = .0015;
        const position = object.geometry.attributes.position;
        const uv = new Float32Array(position.count*2);
        for (let i=0;i<position.count;i++) {
          uv[i*2]=position.getX(i)/4; uv[i*2+1]=position.getZ(i)/4;
        }
        object.geometry.setAttribute('uv',new THREE.BufferAttribute(uv,2));
      }
      material.needsUpdate = true;
    }
  });
}

export function createFixtureLighting(scene, navigation) {
  const group = new THREE.Group(); group.visible = false; scene.add(group);
  const fixtureCounts = [1,2,3,4].map(unit=>navigation.lights.filter(light=>light.unit===unit).length);
  const lights = Array.from({length:Math.max(...fixtureCounts)},(_,index)=>{
    const light = new THREE.SpotLight(0xfff9f0,0,18,1.12,.65,2);
    light.castShadow = index < 4;
    light.shadow.mapSize.set(1024,1024);
    light.shadow.camera.near = .1; light.shadow.camera.far = 18;
    light.shadow.bias = -.0003; light.shadow.normalBias = .04;
    group.add(light,light.target);
    return light;
  });
  return unit => {
    group.visible = Boolean(unit);
    if (!unit) return;
    const fixtures = navigation.lights.filter(light=>light.unit===unit);
    // Spread the four shadow maps across the unit; the remaining fixtures
    // provide fill. Static shadow maps are reused while the visitor walks.
    const sorted = [...fixtures].sort((a,b)=>a.position[0]-b.position[0] || a.position[2]-b.position[2]);
    const shadowFixtures = [...new Set([sorted[0],sorted[Math.floor(sorted.length/3)],sorted[Math.floor(sorted.length*2/3)],sorted.at(-1)])];
    const ordered = [...shadowFixtures,...fixtures.filter(light=>!shadowFixtures.includes(light))];
    lights.forEach((light,index)=>{
      const fixture = ordered[index]; light.intensity = fixture ? 48 : 0;
      if (!fixture) return;
      light.position.fromArray(fixture.position);
      light.target.position.set(light.position.x,0,light.position.z);
    });
  };
}
