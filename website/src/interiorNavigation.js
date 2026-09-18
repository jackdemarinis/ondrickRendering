const feet = .3048;
const edges = [0, 72, 120, 168, 216];
export function canOccupy(x, z, unit, colliders, radius = .22) {
  if (x - radius < (edges[unit - 1] + 5 / 12) * feet || x + radius > (edges[unit] - 5 / 12) * feet || z - radius < -(75 - 5 / 12) * feet || z + radius > -5 / 12 * feet) return false;
  return !colliders.some(box => x + radius > box.min[0] && x - radius < box.max[0] && z + radius > box.min[1] && z - radius < box.max[1]);
}
export function stepPosition(position, dx, dz, unit, colliders) {
  let [x, z] = position;
  // Small swept steps prevent crossing thin CAD partitions during a slow frame.
  const steps = Math.max(1, Math.ceil(Math.hypot(dx, dz) / .08));
  for (let i = 0; i < steps; i++) {
    if (canOccupy(x + dx / steps, z, unit, colliders)) x += dx / steps;
    if (canOccupy(x, z + dz / steps, unit, colliders)) z += dz / steps;
  }
  return [x, z];
}
