/** did a shot going a0 to a1 touch something going b0 to b1? r is both sizes added. gives when (0 to 1), or -1 */
export function sweepHit(a0, a1, b0, b1, r) {
  const px = a0.x - b0.x, py = a0.y - b0.y, pz = a0.z - b0.z, dx = a1.x - a0.x - b1.x + b0.x, dy = a1.y - a0.y - b1.y + b0.y, dz = a1.z - a0.z - b1.z + b0.z;
  const c = px * px + py * py + pz * pz - r * r; if (c <= 0) return 0; const a = dx * dx + dy * dy + dz * dz, b = px * dx + py * dy + pz * dz; if (b >= 0 || !a) return -1;
  const D = b * b - a * c; if (D < 0) return -1; const t = (-b - Math.sqrt(D)) / a; return t <= 1 ? t : -1;
}
