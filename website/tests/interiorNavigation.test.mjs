import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { canOccupy, stepPosition } from '../src/interiorNavigation.js';
const navigation=JSON.parse(readFileSync(new URL('../public/media/option1/interiorNavigation.json',import.meta.url)));
test('all four CAD camera entry points are inside clear tenant space',()=>{
  assert.equal(Object.keys(navigation.viewpoints).length,4);
  for(const view of Object.values(navigation.viewpoints)){
    assert.ok(canOccupy(view.position[0],view.position[2],view.unit,navigation.colliders),'Tenant '+view.unit+' has a clear entry');
    const next=stepPosition([view.position[0],view.position[2]],0,-.5,view.unit,navigation.colliders);
    assert.ok(next[1]<view.position[2],'Can walk forward in tenant '+view.unit);
  }
});
test('walking stays inside the selected tenant and cannot tunnel through a thin partition',()=>{
  const obstacles=[{min:[10,-15],max:[10.127,-5]}];
  const next=stepPosition([9,-10],4,0,1,obstacles);
  assert.ok(next[0]<9.79);assert.ok(next[0]>9.6);
  const boundary=stepPosition([20,-10],10,0,1,[]);
  assert.ok(boundary[0]<72*.3048-.22);
  assert.equal(canOccupy(30,-10,1,[]),false);
});
test('wall contact permits sliding along the wall',()=>{
  const next=stepPosition([9.75,-10],.5,.5,1,[{min:[10,-15],max:[10.127,-5]}]);
  assert.ok(next[0]<9.79);assert.ok(next[1]>-9.6);
});
test('browser export includes every interior collection',()=>{
  for(const name of ['interiorArchitecture','interiorSteelIllustrative','interiorFinishesIllustrative','interiorFixturesIllustrative','interiorLightingIllustrative'])assert.ok(navigation.sourceCollections[name]>0,name);
  const glb=readFileSync(new URL('../public/media/option1/ondrick.glb',import.meta.url));
  const scene=JSON.parse(glb.subarray(20,20+glb.readUInt32LE(12)).toString());
  assert.ok(scene.meshes.some(mesh=>mesh.name.includes('interior')));
});
