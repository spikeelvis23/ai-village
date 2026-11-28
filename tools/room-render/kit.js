// kit.js — the 3D furniture kit for My AI Village rooms.
// Layout numbers match the room plan: x 0-480 left to right, y 0-320 top (back wall) to bottom (door).
// One unit is one plan pixel; a standing person is about 27 units tall.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

export const C = {
  gold: '#d4af61', bone: '#ebe6da', black: '#101014', cyan: '#19e3f2', magenta: '#ff3fa4', purple: '#9a6cff',
  green: '#4fe07a', amber: '#ffb24c', rust: '#c0562f', red: '#c0392b', steel: '#9aa3ab', white: '#ffffff',
};

const cache = new Map();
export const mat = (color, o = {}) => {
  const key = color + JSON.stringify(o);
  if (!cache.has(key)) {
    cache.set(key, new THREE.MeshStandardMaterial({
      color, roughness: o.r ?? 0.6, metalness: o.m ?? 0, envMapIntensity: (o.env ?? 1) * 0.5,
      transparent: o.a !== undefined, opacity: o.a ?? 1,
    }));
  }
  return cache.get(key);
};
export const glow = (color, i = 2.2) => {
  const key = `glow${color}${i}`;
  if (!cache.has(key)) cache.set(key, new THREE.MeshStandardMaterial({ color: '#050506', emissive: color, emissiveIntensity: i, roughness: 0.4 }));
  return cache.get(key);
};
export const GOLD = mat(C.gold, { r: 0.22, m: 1 });
export const CHROME = mat('#c9ccd4', { r: 0.18, m: 1 });
export const DARK = mat('#17171c', { r: 0.35, m: 0.3 });
export const leather = (c) => mat(c, { r: 0.45 });
export const wood = (c) => mat(c, { r: 0.4 });
export const stone = (c) => mat(c, { r: 0.18, env: 1.2 });

let seed = 7;
export const reseed = (s) => { seed = s; };
export const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };

const canvasTex = (w, h, draw) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
};
const shadeHex = (hex, amt) => { const c = new THREE.Color(hex); if (amt < 0) c.multiplyScalar(1 + amt); else c.lerp(new THREE.Color('#fff'), amt); return `#${c.getHexString()}`; };

// ---------- floors ----------
export const floorTex = (type, base, second) => canvasTex(2400, 1600, (x, W, H) => {
  const u = W / 480;
  x.fillStyle = base; x.fillRect(0, 0, W, H);
  if (type === 'marble') {
    for (let i = 0; i < 60; i += 1) { const gx = rnd() * W, gy = rnd() * H; const g = x.createRadialGradient(gx, gy, 0, gx, gy, 300 + rnd() * 500); g.addColorStop(0, shadeHex(base, 0.1) + '55'); g.addColorStop(1, shadeHex(base, 0.1) + '00'); x.fillStyle = g; x.fillRect(0, 0, W, H); }
    x.filter = 'blur(1.5px)';
    for (let i = 0; i < 70; i += 1) {
      let px = rnd() * W, py = rnd() * H, a = rnd() * 6.28;
      x.strokeStyle = second; x.globalAlpha = 0.18 + rnd() * 0.4; x.lineWidth = 0.8 + rnd() * 3; x.beginPath(); x.moveTo(px, py);
      for (let s = 0; s < 40 + rnd() * 60; s += 1) { a += (rnd() - 0.5) * 0.7; px += Math.cos(a) * 14; py += Math.sin(a) * 14; x.lineTo(px, py); }
      x.stroke();
    }
    x.filter = 'none'; x.globalAlpha = 0.5; x.strokeStyle = shadeHex(base, -0.5); x.lineWidth = 1.5;
    for (let v = 0; v <= 480; v += 80) { x.beginPath(); x.moveTo(v * u, 0); x.lineTo(v * u, H); x.stroke(); }
    for (let v = 0; v <= 320; v += 80) { x.beginPath(); x.moveTo(0, v * u); x.lineTo(W, v * u); x.stroke(); }
  } else if (type === 'wood') {
    const pw = 5 * u;
    for (let py = 0; py < H; py += pw) {
      for (let px = -rnd() * 300; px < W;) {
        const len = (40 + rnd() * 50) * u;
        x.fillStyle = shadeHex(base, (rnd() - 0.5) * 0.13); x.fillRect(px, py, len, pw);
        x.globalAlpha = 0.12; x.strokeStyle = shadeHex(base, -0.5); x.lineWidth = 1;
        for (let k = 0; k < 5; k += 1) { const gy = py + rnd() * pw; x.beginPath(); x.moveTo(px, gy); x.bezierCurveTo(px + len / 3, gy + (rnd() - 0.5) * 8, px + (len * 2) / 3, gy + (rnd() - 0.5) * 8, px + len, gy); x.stroke(); }
        x.globalAlpha = 0.7; x.fillStyle = shadeHex(base, -0.55); x.fillRect(px, py, 2, pw); x.fillRect(px, py, len, 1.5); x.globalAlpha = 1;
        px += len;
      }
    }
  } else if (type === 'concrete') {
    for (let i = 0; i < 90; i += 1) { const cx = rnd() * W, cy = rnd() * H, r = 150 + rnd() * 400; const g = x.createRadialGradient(cx, cy, 0, cx, cy, r); const c = shadeHex(base, rnd() < 0.5 ? 0.12 : -0.2); g.addColorStop(0, c + '40'); g.addColorStop(1, c + '00'); x.fillStyle = g; x.fillRect(0, 0, W, H); }
    for (let i = 0; i < 9000; i += 1) { x.fillStyle = shadeHex(base, rnd() < 0.5 ? 0.2 : -0.3); x.globalAlpha = 0.25; x.fillRect(rnd() * W, rnd() * H, 2, 2); }
    x.globalAlpha = 0.6; x.fillStyle = shadeHex(base, -0.5);
    for (let v = 120; v < 480; v += 120) x.fillRect(v * u, 0, 2, H);
    for (let v = 107; v < 320; v += 107) x.fillRect(0, v * u, W, 2);
  } else {
    const t = 40 * u;
    for (let py = 0; py < H; py += t) for (let px = 0; px < W; px += t) {
      x.fillStyle = shadeHex(rnd() < 0.5 ? base : second, (rnd() - 0.5) * 0.05); x.fillRect(px, py, t, t);
      const g = x.createLinearGradient(px, py, px + t, py + t); g.addColorStop(0, '#ffffff10'); g.addColorStop(1, '#00000018'); x.fillStyle = g; x.fillRect(px, py, t, t);
      x.fillStyle = shadeHex(base, -0.6); x.fillRect(px, py, t, 2); x.fillRect(px, py, 2, t);
    }
  }
  x.globalAlpha = 1;
});

const rugTex = (color, accent) => canvasTex(512, 512, (x, W, H) => {
  x.fillStyle = color; x.fillRect(0, 0, W, H);
  for (let i = 0; i < 5000; i += 1) { x.fillStyle = shadeHex(color, rnd() < 0.5 ? 0.12 : -0.15); x.globalAlpha = 0.35; x.fillRect(rnd() * W, rnd() * H, 3, 3); }
  x.globalAlpha = 0.9; x.strokeStyle = accent; x.lineWidth = 5; x.strokeRect(22, 22, W - 44, H - 44);
  x.globalAlpha = 0.5; x.lineWidth = 2; x.strokeRect(36, 36, W - 72, H - 72);
  x.globalAlpha = 0.14; x.lineWidth = 3;
  for (let i = -H; i < W; i += 46) { x.beginPath(); x.moveTo(i, 44); x.lineTo(i + H - 88, H - 44); x.stroke(); x.beginPath(); x.moveTo(i + H - 88, 44); x.lineTo(i, H - 44); x.stroke(); }
});

const screenTex = (color, kind = 'bars') => canvasTex(256, 128, (x, W, H) => {
  x.fillStyle = '#04060a'; x.fillRect(0, 0, W, H);
  x.fillStyle = color; x.strokeStyle = color; x.lineWidth = 3;
  if (kind === 'bars') for (let i = 0; i < 16; i += 1) { const h = 14 + rnd() * 80; x.globalAlpha = 0.55 + rnd() * 0.45; x.fillRect(10 + i * 15, H - 10 - h, 10, h); }
  if (kind === 'line') { x.beginPath(); let y = H * 0.6; x.moveTo(6, y); for (let i = 1; i <= 24; i += 1) { y += (rnd() - 0.55) * 26; y = Math.max(14, Math.min(H - 14, y)); x.lineTo(6 + i * 10, y); } x.stroke(); x.globalAlpha = 0.25; for (let i = 0; i < 5; i += 1) x.fillRect(6, 20 + i * 22, W - 12, 1); }
  if (kind === 'grid') for (let r = 0; r < 4; r += 1) for (let c = 0; c < 8; c += 1) { x.globalAlpha = rnd() < 0.35 ? 1 : 0.22; x.fillRect(8 + c * 31, 8 + r * 30, 25, 23); }
  if (kind === 'text') for (let r = 0; r < 7; r += 1) { x.globalAlpha = r === 0 ? 1 : 0.55; x.fillRect(12, 12 + r * 16, r === 0 ? 150 : 60 + rnd() * 160, r === 0 ? 9 : 5); }
  if (kind === 'map') { x.globalAlpha = 0.3; for (let i = 0; i < 9; i += 1) { x.beginPath(); x.ellipse(40 + rnd() * 180, 30 + rnd() * 70, 14 + rnd() * 30, 8 + rnd() * 16, rnd() * 3, 0, 6.3); x.fill(); } x.globalAlpha = 1; for (let i = 0; i < 26; i += 1) { x.beginPath(); x.arc(14 + rnd() * 228, 12 + rnd() * 104, 2.5, 0, 6.3); x.fill(); } }
  x.globalAlpha = 1;
});
const screenMat = (color, kind) => { const t = screenTex(color, kind); return new THREE.MeshStandardMaterial({ color: '#000', emissive: '#fff', emissiveMap: t, emissiveIntensity: 1.9, roughness: 0.3 }); };

// ---------- the kit ----------
export const makeKit = (g) => {
  const T = (x, y) => [x - 240, y - 160];
  const mesh = (geo, m, parent = g) => { const o = new THREE.Mesh(geo, m); o.castShadow = true; o.receiveShadow = true; parent.add(o); return o; };
  const boxGeo = (w, h, d, r) => { const lim = Math.min(w, h, d) / 2; const rr = Math.min(r ?? 0.6, lim * 0.9); return rr < 0.12 ? new THREE.BoxGeometry(w, h, d) : new RoundedBoxGeometry(w, h, d, 3, rr); };
  // box by plan rectangle: left, top, width, depth, then height and lift off the floor.
  const box = (x, y, w, d, h, m, y0 = 0, r) => { const o = mesh(boxGeo(w, h, d, r), m); const [tx, tz] = T(x + w / 2, y + d / 2); o.position.set(tx, y0 + h / 2, tz); return o; };
  const cyl = (cx, cy, r, h, m, y0 = 0, rTop = r, seg = 40) => { const o = mesh(new THREE.CylinderGeometry(rTop, r, h, seg), m); const [tx, tz] = T(cx, cy); o.position.set(tx, y0 + h / 2, tz); return o; };
  const sph = (cx, cy, r, m, yc) => { const o = mesh(new THREE.SphereGeometry(r, 32, 20), m); const [tx, tz] = T(cx, cy); o.position.set(tx, yc, tz); return o; };
  // A group you can turn: face 'S' (toward the door), 'N', 'E' or 'W'.
  const ROT = { S: 0, E: Math.PI / 2, N: Math.PI, W: -Math.PI / 2 };
  const grp = (cx, cy, face = 'S') => { const o = new THREE.Group(); const [tx, tz] = T(cx, cy); o.position.set(tx, 0, tz); o.rotation.y = typeof face === 'number' ? face : ROT[face]; g.add(o); return o; };
  const part = (p, x, z, w, d, h, m, y0 = 0, r) => { const o = mesh(boxGeo(w, h, d, r), m, p); o.position.set(x, y0 + h / 2, z); return o; };
  const pcyl = (p, x, z, r, h, m, y0 = 0, rTop = r) => { const o = mesh(new THREE.CylinderGeometry(rTop, r, h, 32), m, p); o.position.set(x, y0 + h / 2, z); return o; };
  const accent = (cx, cy, color, i = 1, h = 34, dist = 190) => { const l = new THREE.PointLight(color, 520 * i, dist, 1.6); const [tx, tz] = T(cx, cy); l.position.set(tx, h, tz); g.add(l); return l; };

  const chair = (cx, cy, color = '#2a2a33', face = 'S') => {
    const p = grp(cx, cy, face), m = leather(color);
    pcyl(p, 0, 0, 3.6, 0.6, CHROME); pcyl(p, 0, 0, 0.6, 5, CHROME, 0.6);
    part(p, 0, 0.3, 8, 8, 2.2, m, 5.4, 1); part(p, 0, -3.6, 8, 1.8, 9, m, 6.4, 0.8);
    return p;
  };
  const exec = (cx, cy, color = '#1c1c22', face = 'S') => {
    const p = grp(cx, cy, face), m = leather(color);
    pcyl(p, 0, 0, 4.6, 0.7, GOLD); pcyl(p, 0, 0, 0.8, 5, GOLD, 0.7);
    part(p, 0, 0.4, 10.5, 10, 2.8, m, 5.6, 1.2); part(p, 0, -4.6, 10.5, 2.4, 14, m, 6.6, 1.1); part(p, 0, -4.4, 6, 1, 3.4, GOLD, 19.4, 0.4);
    part(p, -5.6, 0.4, 1.4, 8, 1.2, GOLD, 10.5, 0.4); part(p, 5.6, 0.4, 1.4, 8, 1.2, GOLD, 10.5, 0.4);
    return p;
  };
  const stool = (cx, cy, color = C.red) => { cyl(cx, cy, 2.6, 0.5, CHROME); cyl(cx, cy, 0.5, 7, CHROME, 0.5); cyl(cx, cy, 3.2, 1.6, leather(color), 7.5); };
  const monitor = (cx, cy, color = C.cyan, w = 9, face = 'N', kind = 'bars') => {
    const p = grp(cx, cy, face);
    part(p, 0, 0, 3.4, 2.2, 0.3, DARK, 11.6, 0); part(p, 0, 0, 0.5, 0.5, 2.6, DARK, 11.9, 0);
    part(p, 0, 0.1, w + 0.6, 0.5, 6.1, DARK, 13.6, 0.15); const s = mesh(new THREE.PlaneGeometry(w, 5.5), screenMat(color, kind), p); s.position.set(0, 16.65, 0.38);
    const b = mesh(new THREE.PlaneGeometry(w, 5.5), glow(color, 0.6), p); b.position.set(0, 16.65, -0.18); b.rotation.y = Math.PI;
    return p;
  };
  const desk = (cx, cy, w, d, o = {}) => {
    const top = o.top || stone('#1b1b21'), base = o.base || wood('#2a211d');
    box(cx - w / 2, cy - d / 2, w, d, 1.3, top, 10.2, 0.3);
    box(cx - w / 2 + 1, cy - d / 2 + 1, 1.6, d - 2, 10.2, base, 0, 0.2); box(cx + w / 2 - 2.6, cy - d / 2 + 1, 1.6, d - 2, 10.2, base, 0, 0.2);
    box(cx - w / 2 + 2.6, cy + d / 2 - 2.2, w - 5.2, 0.9, 7.5, base, 2.7, 0.2);
    if (o.trim !== false) box(cx - w / 2, cy + d / 2 - 0.25, w, 0.35, 0.5, o.trim || GOLD, 10.6, 0);
  };
  const rug = (x, y, w, d, color, accentColor = C.gold) => {
    const m = new THREE.MeshStandardMaterial({ map: rugTex(color, accentColor), roughness: 1 });
    const o = mesh(boxGeo(w, 0.5, d, 0.2), m); const [tx, tz] = T(x + w / 2, y + d / 2); o.position.set(tx, 0.25, tz); o.castShadow = false; return o;
  };
  // The owner's place: rug, executive chair facing the door, stone desk with screens, and a light.
  const ownerDesk = (cx, cy, o = {}) => {
    const w = o.w || 46;
    rug(cx - w / 2 - 16, cy - 20, w + 32, 50, o.rug || '#2c2038', o.light || C.gold);
    exec(cx, cy - 6, o.chair || '#1c1c22', 'S');
    desk(cx, cy + 9, w, 14, { top: o.top, base: o.base });
    const sc = o.screens || [C.cyan]; const sw = Math.min(11, (w - 10) / sc.length);
    sc.forEach((col, i) => monitor(cx - ((sc.length - 1) * (sw + 1)) / 2 + i * (sw + 1), cy + 12, col, sw, 'N', o.kind || (i % 2 ? 'line' : 'bars')));
    box(cx - 5, cy + 5, 10, 3.4, 0.4, DARK, 11.5, 0.1);
    cyl(cx + w / 2 - 4, cy + 5, 1.2, 0.3, GOLD, 11.5); cyl(cx + w / 2 - 4, cy + 5, 0.25, 4, GOLD, 11.8); cyl(cx + w / 2 - 4, cy + 5, 1.8, 1.8, glow(o.light || C.amber, 2.6), 15.6, 1.1);
    accent(cx, cy + 2, o.light || C.amber, 0.55, 30, 120);
  };
  const sofa = (cx, cy, w, color = '#3a3a48', face = 'S') => {
    const p = grp(cx, cy, face), m = mat(color, { r: 0.85 }), m2 = mat(shadeHex(color, 0.12), { r: 0.9 });
    part(p, 0, 0, w, 14, 3.4, m, 1.2, 1); part(p, 0, -5.4, w, 3.4, 9.5, m, 1.2, 1.2);
    part(p, -w / 2 + 1.7, 0, 3.4, 14, 7, m, 1.2, 1.2); part(p, w / 2 - 1.7, 0, 3.4, 14, 7, m, 1.2, 1.2);
    const n = Math.max(1, Math.round((w - 7) / 22)), cw = (w - 7.4) / n;
    for (let i = 0; i < n; i += 1) { part(p, -w / 2 + 3.7 + cw / 2 + i * cw, 1.2, cw - 0.5, 10, 2.6, m2, 4.4, 1.2); part(p, -w / 2 + 3.7 + cw / 2 + i * cw, -3.2, cw - 0.8, 2.4, 5.4, m2, 6.6, 1.1); }
    [-1, 1].forEach((s) => [-1, 1].forEach((t) => pcyl(p, s * (w / 2 - 2), t * 5.5, 0.5, 1.2, GOLD)));
    return p;
  };
  const armchair = (cx, cy, color, face = 'S') => sofa(cx, cy, 15, color, face);
  const table = (x, y, w, d, m = stone('#1b1b21'), h = 10) => {
    box(x, y, w, d, 1.1, m, h - 1.1, 0.3);
    [[x + 1.5, y + 1.5], [x + w - 2.5, y + 1.5], [x + 1.5, y + d - 2.5], [x + w - 2.5, y + d - 2.5]].forEach(([lx, ly]) => box(lx, ly, 1, 1, h - 1.1, GOLD, 0, 0));
  };
  const round = (cx, cy, r, m = stone('#1b1b21'), h = 9) => { cyl(cx, cy, r * 0.45, 0.6, GOLD); cyl(cx, cy, 0.9, h - 1.6, GOLD, 0.6); cyl(cx, cy, r, 1, m, h - 1); };
  const plant = (cx, cy, s = 1) => {
    cyl(cx, cy, 4.2 * s, 8 * s, mat('#15151a', { r: 0.3 }), 0, 5 * s); cyl(cx, cy, 5.1 * s, 0.7 * s, GOLD, 7.6 * s);
    cyl(cx, cy, 0.6 * s, 12 * s, mat('#3b2a1e', { r: 0.9 }), 8 * s);
    const greens = ['#1f5a32', '#2f7a44', '#3f9a56', '#1a4a2a'];
    for (let i = 0; i < 22; i += 1) {
      const a = rnd() * 6.28, rr = (2 + rnd() * 7) * s, hh = (16 + rnd() * 13) * s;
      const o = mesh(new THREE.SphereGeometry((2.4 + rnd() * 2.2) * s, 10, 8), mat(greens[i % 4], { r: 0.7 }));
      const [tx, tz] = T(cx, cy); o.position.set(tx + Math.cos(a) * rr, hh, tz + Math.sin(a) * rr); o.scale.set(1.5, 0.45, 0.9); o.rotation.set(rnd() * 0.9, a, rnd() * 0.9);
    }
  };
  const lamp = (cx, cy, color = C.amber) => { cyl(cx, cy, 3, 0.5, GOLD); cyl(cx, cy, 0.35, 24, GOLD, 0.5); cyl(cx, cy, 3.2, 5.5, glow(color, 2.4), 24, 2.2); accent(cx, cy, color, 0.3, 22, 90); };
  const pedestal = (cx, cy, color = C.gold, kind = 'knot') => {
    box(cx - 4.5, cy - 4.5, 9, 9, 12, stone('#cdc7ba'), 0, 0.3); box(cx - 4.8, cy - 4.8, 9.6, 9.6, 0.5, GOLD, 12, 0);
    const m = color === C.gold ? GOLD : mat(color, { r: 0.25, m: 0.6 }); const [tx, tz] = T(cx, cy);
    const geo = kind === 'knot' ? new THREE.TorusKnotGeometry(2.6, 0.75, 90, 12) : kind === 'gem' ? new THREE.OctahedronGeometry(3.6) : kind === 'ring' ? new THREE.TorusGeometry(3, 0.8, 14, 40) : new THREE.SphereGeometry(3.2, 32, 20);
    const o = mesh(geo, m); o.position.set(tx, 17.2, tz); if (kind === 'ring') o.rotation.y = 0.6;
    return o;
  };
  // A long low cabinet against a side wall ('L' or 'R') with styled objects on top.
  const credenza = (side, y, len, body = wood('#231c1a'), colors = [C.gold, C.bone, C.cyan]) => {
    const x = side === 'L' ? 7 : 462;
    box(x, y, 11, len, 9.5, body, 0.8, 0.3); box(x, y, 11, len, 0.5, GOLD, 10.3, 0); box(x + 1.5, y + 1, 8, len - 2, 0.8, DARK, 0, 0);
    for (let yy = y + 5, i = 0; yy < y + len - 4; yy += 9, i += 1) {
      const c = colors[i % colors.length], k = i % 3;
      if (k === 0) cyl(x + 5.5, yy, 1.6, 5 + (i % 2) * 2, mat(c, { r: 0.3, m: c === C.gold ? 1 : 0 }), 10.8, 0.9);
      if (k === 1) { box(x + 2.5, yy - 2.5, 6, 1.4, 4.6, mat(c, { r: 0.6 }), 10.8, 0.1); box(x + 2.5, yy - 0.8, 6, 1.2, 4, mat(shadeHex(c, -0.4), { r: 0.6 }), 10.8, 0.1); }
      if (k === 2) sph(x + 5.5, yy, 2, mat(c, { r: 0.2, m: 0.7 }), 12.8);
    }
  };
  // A bookcase against the back wall.
  const bookcase = (x, w, colors, body = wood('#231c1a')) => {
    box(x, 14, w, 8, 34, body, 0, 0.2);
    for (let r = 0; r < 3; r += 1) {
      box(x + 1, 20.2, w - 2, 2, 0.5, GOLD, 9 + r * 10, 0);
      for (let bx = x + 2; bx < x + w - 4;) { const bw = 1.4 + rnd() * 1.8, bh = 5.5 + rnd() * 2.8; if (rnd() < 0.85) box(bx, 19.5, bw, 4, bh, mat(colors[Math.floor(rnd() * colors.length)], { r: 0.6 }), 9.5 + r * 10 - 8, 0.1); bx += bw + 0.3; }
    }
    box(x + 2, 21.9, w - 4, 0.4, 0.4, glow(C.amber, 1.6), 33, 0);
  };
  // A screen mounted on the back wall.
  const wscreen = (x, w, color = C.cyan, kind = 'bars', h = 22) => {
    box(x - 1, 13.2, w + 2, 1.4, h + 2, DARK, 15, 0.2);
    const s = mesh(new THREE.PlaneGeometry(w, h), screenMat(color, kind)); const [tx, tz] = T(x + w / 2, 14.75); s.position.set(tx, 16 + h / 2, tz);
  };
  // A screen standing on the floor facing the door.
  const fscreen = (cx, cy, w, color, kind = 'text', face = 'S') => {
    const p = grp(cx, cy, face); p.rotation.x = -0.55; part(p, 0, 0, w * 0.5, 4, 0.6, GOLD); part(p, 0, 0, 1, 1, 9, GOLD, 0.6, 0); part(p, 0, 0, w + 1, 0.8, 13, DARK, 8, 0.2);
    const s = mesh(new THREE.PlaneGeometry(w, 12), screenMat(color, kind), p); s.position.set(0, 14.5, 0.45);
    const b = mesh(new THREE.PlaneGeometry(w, 12), glow(color, 0.5), p); b.position.set(0, 14.5, -0.45); b.rotation.y = Math.PI; return p;
  };
  const crate = (x, y, s, color, y0 = 0) => { box(x, y, s, s, s * 0.8, mat(color, { r: 0.7 }), y0, 0.3); box(x + s / 2 - 0.6, y - 0.05, 1.2, s + 0.1, s * 0.8 + 0.1, mat(shadeHex(color, -0.4), { r: 0.6 }), y0, 0); };
  const glassCase = (x, y, w, d, fill) => {
    box(x, y, w, d, 8, DARK, 0, 0.3); box(x - 0.3, y - 0.3, w + 0.6, d + 0.6, 0.5, GOLD, 8, 0);
    if (fill) fill();
    const o = box(x + 0.6, y + 0.6, w - 1.2, d - 1.2, 9, mat('#bfefff', { r: 0.05, a: 0.16, env: 2 }), 8.5, 0.2); o.castShadow = false;
    box(x + 1, y + 1, w - 2, d - 2, 0.25, mat('#2a2a30', { r: 0.3 }), 8.5, 0); box(x + 0.6, y + 0.6, w - 1.2, 0.4, 0.4, glow(C.amber, 0.9), 8.6, 0);
  };
  const goldBars = (x, y, y0 = 8.8) => { for (let r = 0; r < 3; r += 1) for (let k = 0; k < 3 - r; k += 1) box(x + k * 6.2 + r * 3.1, y, 5.6, 9, 2.4, GOLD, y0 + r * 2.5, 0.3); };
  const dressForm = (cx, cy, color) => {
    cyl(cx, cy, 4, 0.6, GOLD); cyl(cx, cy, 0.4, 13, GOLD, 0.6);
    const t = mesh(new THREE.CylinderGeometry(3.6, 2.5, 10, 24), mat(color, { r: 0.8 })); const [tx, tz] = T(cx, cy); t.position.set(tx, 18.5, tz); t.scale.z = 0.62;
    const s = mesh(new THREE.SphereGeometry(3.6, 24, 12, 0, 6.3, 0, 1.57), mat(color, { r: 0.8 })); s.position.set(tx, 23.4, tz); s.scale.set(1, 0.45, 0.62);
    cyl(cx, cy, 0.9, 1.4, GOLD, 24.6);
  };
  const rack = (x, y, w, colors, along = 'x') => {
    const len = w;
    if (along === 'x') { box(x, y, 0.8, 0.8, 23, CHROME, 0, 0); box(x + len - 0.8, y, 0.8, 0.8, 23, CHROME, 0, 0); box(x, y, len, 0.8, 0.8, CHROME, 22.4, 0); box(x - 1, y - 3, 2.8, 7, 0.5, CHROME, 0, 0); box(x + len - 1.8, y - 3, 2.8, 7, 0.5, CHROME, 0, 0);
      for (let i = 0, gx = x + 3; gx < x + len - 4; gx += 3.4, i += 1) box(gx, y - 3.4, 2, 7.6, 11 + (i % 3) * 2, mat(colors[i % colors.length], { r: 0.9 }), 10.5 - (i % 3) * 2, 0.6); }
  };
  const ring = (cx, cy, r, color, i = 2.2, t = 0.5) => { const o = mesh(new THREE.TorusGeometry(r, t, 8, 120), glow(color, i)); const [tx, tz] = T(cx, cy); o.position.set(tx, 0.3, tz); o.rotation.x = Math.PI / 2; o.castShadow = false; return o; };
  const strip = (x, y, w, d, color, y0 = 0.05, i = 2.2) => { const o = box(x, y, w, d, 0.35, glow(color, i), y0, 0); o.castShadow = false; return o; };
  const cabinetArcade = (cx, cy, color, face = 'S') => {
    const p = grp(cx, cy, face); part(p, 0, 0, 11, 11, 24, mat('#17171f', { r: 0.4 }), 0, 0.5); part(p, 0, 4.2, 9.4, 3, 0.6, DARK, 11, 0.1);
    const s = mesh(new THREE.PlaneGeometry(8.6, 7), screenMat(color, 'grid'), p); s.position.set(0, 17, 5.2); s.rotation.x = -0.5;
    part(p, 0, 4.6, 10.4, 1.6, 3.4, glow(color, 2.4), 21.4, 0.2); part(p, -2, 5.2, 1, 1, 1, glow(C.amber, 2), 11.6, 0.4); part(p, 2, 5.2, 1, 1, 1, glow(C.magenta, 2), 11.6, 0.4);
    return p;
  };
  return { T, mesh, box, cyl, sph, grp, part, pcyl, accent, chair, exec, stool, monitor, desk, rug, ownerDesk, sofa, armchair, table, round, plant, lamp, pedestal, credenza, bookcase, wscreen, fscreen, crate, glassCase, goldBars, dressForm, rack, ring, strip, cabinetArcade, screenMat, shadeHex };
};
