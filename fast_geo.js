// three.js의 법선·경계 구 계산을 형식 배열로 바로 한다 — 식과 순서가 같아 결과(숫자)는 완전히 같고, 동네를 지을 때 몇 초를 아낀다.
// 섞어 담은(interleaved)·정규화된 속성이나 모프가 있는 모양은 원래 함수를 그대로 쓴다.
import * as THREE from "three";

const P = THREE.BufferGeometry.prototype;
const plain = (a) => !!a && a.itemSize === 3 && !a.isInterleavedBufferAttribute && !a.isGLBufferAttribute && !a.normalized && a.array instanceof Float32Array;

const normals0 = P.computeVertexNormals;
P.computeVertexNormals = function computeVertexNormals() {
  const pos = this.attributes.position, had = this.attributes.normal, ix = this.index;
  if (!plain(pos) || (had && !plain(had)) || (ix && ix.normalized)) return normals0.call(this);
  let nor = had;
  if (!nor) this.setAttribute("normal", (nor = new THREE.BufferAttribute(new Float32Array(pos.count * 3), 3)));
  else nor.array.fill(0, 0, nor.count * 3);
  const p = pos.array, n = nor.array, I = ix ? ix.array : null, il = I ? ix.count : pos.count;
  for (let i = 0; i < il; i += 3) {
    const a = (I ? I[i] : i) * 3, b = (I ? I[i + 1] : i + 1) * 3, c = (I ? I[i + 2] : i + 2) * 3;
    const bx = p[b], by = p[b + 1], bz = p[b + 2];
    const ux = p[c] - bx, uy = p[c + 1] - by, uz = p[c + 2] - bz, vx = p[a] - bx, vy = p[a + 1] - by, vz = p[a + 2] - bz;
    const x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx;
    if (I) {
      const ax = n[a] + x, ay = n[a + 1] + y, az = n[a + 2] + z, cx = n[b] + x, cy = n[b + 1] + y, cz = n[b + 2] + z, dx = n[c] + x, dy = n[c + 1] + y, dz = n[c + 2] + z;
      n[a] = ax; n[a + 1] = ay; n[a + 2] = az; n[b] = cx; n[b + 1] = cy; n[b + 2] = cz; n[c] = dx; n[c + 1] = dy; n[c + 2] = dz;
    } else {
      n[a] = n[b] = n[c] = x; n[a + 1] = n[b + 1] = n[c + 1] = y; n[a + 2] = n[b + 2] = n[c + 2] = z;
    }
  }
  for (let i = 0, l = nor.count * 3; i < l; i += 3) {
    const x = n[i], y = n[i + 1], z = n[i + 2], k = 1 / (Math.sqrt(x * x + y * y + z * z) || 1);
    n[i] = x * k; n[i + 1] = y * k; n[i + 2] = z * k;
  }
  nor.needsUpdate = true;
};

const sphere0 = P.computeBoundingSphere;
P.computeBoundingSphere = function computeBoundingSphere() {
  const pos = this.attributes.position;
  if (!plain(pos) || this.morphAttributes.position || !pos.count) return sphere0.call(this);
  const p = pos.array, l = pos.count * 3;
  let x0 = Infinity, y0 = Infinity, z0 = Infinity, x1 = -Infinity, y1 = -Infinity, z1 = -Infinity;
  for (let i = 0; i < l; i += 3) {
    const x = p[i], y = p[i + 1], z = p[i + 2];
    if (x !== x || y !== y || z !== z) return sphere0.call(this); // 잘못된 값은 원래 함수가 알린다
    if (x < x0) x0 = x; if (x > x1) x1 = x;
    if (y < y0) y0 = y; if (y > y1) y1 = y;
    if (z < z0) z0 = z; if (z > z1) z1 = z;
  }
  const cx = (x0 + x1) * 0.5, cy = (y0 + y1) * 0.5, cz = (z0 + z1) * 0.5;
  let r = 0;
  for (let i = 0; i < l; i += 3) { const x = cx - p[i], y = cy - p[i + 1], z = cz - p[i + 2], d = x * x + y * y + z * z; if (d > r) r = d; }
  (this.boundingSphere ||= new THREE.Sphere()).center.set(cx, cy, cz);
  this.boundingSphere.radius = Math.sqrt(r);
};
