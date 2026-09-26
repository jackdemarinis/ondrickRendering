import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const glb=readFileSync(new URL('../public/media/option1/ondrick.glb',import.meta.url));
const jsonLength=glb.readUInt32LE(12);
const model=JSON.parse(glb.subarray(20,20+jsonLength));
const binaryOffset=28+jsonLength;
function vectors(index){
  const accessor=model.accessors[index],view=model.bufferViews[accessor.bufferView];
  assert.equal(accessor.componentType,5126);
  return Array.from({length:accessor.count},(_,i)=>Array.from({length:3},(_,axis)=>glb.readFloatLE(binaryOffset+(view.byteOffset||0)+(accessor.byteOffset||0)+i*(view.byteStride||12)+axis*4)));
}
test('exported ceiling is below the measured roof and faces into the building',()=>{
  const liner=model.meshes.find(mesh=>mesh.name==='interiorRoofLinerIllustrative');
  assert.ok(liner,'Ceiling has a separate surface for back-face culling');
  for(const primitive of liner.primitives){
    for(const [x,y,z] of vectors(primitive.attributes.POSITION)){
      const planY=-z/.3048;
      const roofHeight=(24+Math.min(planY,75-planY)/12)*.3048;
      assert.ok(Math.abs(roofHeight-y-.0254)<.00001,'One-inch clearance prevents roof z-fighting');
      assert.ok(x>=0&&x<=216*.3048+.00001);
    }
    for(const normal of vectors(primitive.attributes.NORMAL))assert.ok(normal[1]<-.99,'Liner normals point down');
  }
});
test('interior fixtures retain exported positions within their assigned tenants',()=>{
  const navigation=JSON.parse(readFileSync(new URL('../public/media/option1/interiorNavigation.json',import.meta.url)));
  assert.equal(navigation.lights.length,45);
  const edges=[0,72,120,168,216].map(value=>value*.3048);
  for(const fixture of navigation.lights){
    const [x,y,z]=fixture.position;
    assert.ok(x>edges[fixture.unit-1]&&x<edges[fixture.unit]);
    assert.ok(y>2&&y<8.3&&z<0&&z>-75*.3048);
  }
  for(const unit of [1,2,3,4])assert.ok(navigation.lights.some(light=>light.unit===unit));
});
