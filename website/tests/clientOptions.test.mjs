import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const feet = .3048;
function readModel(option) {
  const bytes = readFileSync(new URL(`../public/media/option${option}/ondrick.glb`, import.meta.url));
  const jsonLength = bytes.readUInt32LE(12);
  const model = JSON.parse(bytes.subarray(20, 20 + jsonLength));
  const binaryOffset = 28 + jsonLength;
  function positions(meshName) {
    const mesh = model.meshes.find(mesh => mesh.name === meshName);
    assert.ok(mesh, meshName);
    return mesh.primitives.flatMap(primitive => {
      const accessor = model.accessors[primitive.attributes.POSITION];
      const view = model.bufferViews[accessor.bufferView];
      assert.equal(accessor.componentType, 5126);
      return Array.from({ length: accessor.count }, (_, index) => Array.from({ length: 3 }, (_, axis) =>
        bytes.readFloatLE(binaryOffset + (view.byteOffset || 0) + (accessor.byteOffset || 0) + index * (view.byteStride || 12) + axis * 4)));
    });
  }
  return { model, positions };
}
for (const option of [1, 2]) {
  test(`option ${option} has the full entrance accent and only the 27-foot front canopy`, () => {
    const { model, positions } = readModel(option);
    const accent = positions('clientAreaThree');
    const accentZ = accent.map(p => p[2] / feet);
    assert.ok(Math.abs(Math.min(...accentZ) + 45 + 1 / 3) < .001);
    // The corrected entrance joint ends cleanly at the wall plane.
    assert.ok(Math.abs(Math.max(...accentZ)) < .001);
    assert.ok(accent.every(p => p[1] / feet >= 10 - .001));
    const nearCorner = ([x, y, z]) => Math.abs(x) < .42 * feet && Math.abs(z) < .42 * feet && y > 10.01 * feet && y < 24 * feet;
    assert.ok(!accent.filter(nearCorner).some(([x, , z]) => x > .001 && Math.abs(z) < .00001), 'Front wall has no end face overlaid on service wall');
    assert.ok(!positions('clientAreaFour').filter(nearCorner).some(([x, , z]) => Math.abs(x) < .00001 && z < -.001), 'Service wall has no end face overlaid on front wall');
    const roof = positions('Standing seam galvanized charcoal');
    const canopy = roof.filter(([x, y]) => x < -feet && y / feet < 12);
    const canopyZ = canopy.map(p => p[2] / feet);
    assert.ok(Math.abs(Math.max(...canopyZ) - Math.min(...canopyZ) - 27) < .001);
    assert.ok(!roof.some(([x, y, z]) => x > feet && z > feet && y / feet < 12), 'Side canopy is removed');
    const color = name => model.materials.find(m => m.name === `web${name}`).pbrMetallicRoughness.baseColorFactor;
    const green = color(option === 1 ? 'clientAreaThree' : 'clientAreaFour');
    const gray = color(option === 1 ? 'clientAreaFour' : 'clientAreaThree');
    assert.ok(green[1] > green[0] * 2 && green[1] > green[2]);
    assert.ok(gray[0] > .5 && Math.abs(gray[0] - gray[1]) < .04);
    const white = color('clientAreaFiveWhite');
    assert.ok(white.slice(0, 3).every(value => value > .79));
  });
}
test('both browser options share the same navigation and physical geometry', () => {
  const first = readModel(1), second = readModel(2);
  assert.deepEqual(first.model.meshes.map(m => m.name), second.model.meshes.map(m => m.name));
  for (const name of ['clientAreaThree', 'clientAreaFour', 'clientAreaFiveWhite', 'Standing seam galvanized charcoal']) {
    assert.deepEqual(first.positions(name), second.positions(name));
  }
  const navigation = option => JSON.parse(readFileSync(new URL(`../public/media/option${option}/interiorNavigation.json`, import.meta.url)));
  assert.deepEqual(navigation(1), navigation(2));
});
