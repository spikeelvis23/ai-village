// rooms.js — the 14 rooms of My AI Village, described in plan coordinates (480 x 320).
import * as THREE from 'three';
import { C, mat, glow, GOLD, CHROME, DARK, leather, wood, stone, rnd } from './kit.js';

const corners = (k, list = [[30, 40], [450, 40], [30, 290], [450, 290]]) => list.forEach(([x, y]) => k.plant(x, y));

export const ROOMS = {
  // Town Hall: the chief of staff's command hall and the morning meeting table.
  townhall: { floor: ['marble', '#1d1c22', '#c9a86a'], wall: '#26232c', neon: C.gold, build: (k) => {
    [36, 92, 344, 400].forEach((x, i) => k.wscreen(x, 44, i % 2 ? C.purple : C.cyan, i % 2 ? 'line' : 'bars'));
    k.ownerDesk(240, 56, { rug: '#3a2548', screens: [C.amber, C.cyan, C.amber], w: 58 });
    // The council table: 12 chairs, and one gold chair at the head for Spike.
    k.rug(88, 138, 300, 112, '#2e1f3c');
    k.table(128, 180, 226, 26, stone('#2a2630'), 10.5); k.box(136, 192.5, 210, 1, 0.3, glow(C.gold, 1.8), 10.5, 0);
    for (let i = 0; i < 6; i += 1) { k.chair(150 + i * 36, 170, '#5a3f8a', 'S'); k.chair(150 + i * 36, 216, '#5a3f8a', 'N'); k.box(145 + i * 36, 183, 10, 7, 0.3, glow(i % 2 ? C.cyan : C.purple, 0.9), 10.5, 0.1); k.box(145 + i * 36, 197, 10, 7, 0.3, glow(i % 2 ? C.purple : C.cyan, 0.9), 10.5, 0.1); }
    { const p = k.grp(108, 193, 'E'); k.pcyl(p, 0, 0, 6.5, 0.8, GOLD); k.pcyl(p, 0, 0, 1, 5, GOLD, 0.8); k.part(p, 0, 0.6, 14, 13, 3.2, leather('#3a2548'), 5.8, 1.4); k.part(p, 0, -6, 14, 3, 22, leather('#3a2548'), 6.8, 1.4); k.part(p, 0, -6, 15.2, 1.6, 1.6, GOLD, 28.8, 0.5); k.part(p, -7.6, 0.6, 1.8, 11, 1.6, GOLD, 11, 0.5); k.part(p, 7.6, 0.6, 1.8, 11, 1.6, GOLD, 11, 0.5); k.part(p, 0, -7.7, 6, 0.4, 6, glow(C.gold, 1.6), 20, 0.2); }
    k.ring(108, 193, 15, C.gold, 2, 0.5); k.accent(108, 193, C.amber, 0.5, 34, 90);
    k.fscreen(372, 193, 30, C.amber, 'grid', 'W');
    // Day, week and month agenda boards.
    [[356, C.amber], [390, C.cyan], [424, C.purple]].forEach(([x, c]) => k.fscreen(x, 100, 24, c, 'grid'));
    // A model of the town on a round table.
    k.round(86, 96, 19, stone('#2a2630'), 10); k.cyl(86, 96, 14, 0.5, mat('#0e1a22', { r: 0.3 }), 10);
    [[78, 90, 4, 9, C.cyan], [88, 87, 3, 6, C.magenta], [82, 100, 5, 5, C.amber], [93, 97, 3, 11, C.purple], [75, 99, 3, 4, C.green], [90, 104, 4, 3, C.cyan]].forEach(([x, y, s, h, c]) => { k.box(x, y, s, s, h, mat('#20222c', { r: 0.4 }), 10.5, 0.2); k.box(x, y, s, s, 0.4, glow(c, 2), 10.5 + h, 0); });
    k.accent(86, 96, C.cyan, 0.4, 26, 90);
    k.rug(22, 252, 96, 44, '#2e1f3c'); k.rug(362, 252, 96, 44, '#2e1f3c');
    k.sofa(70, 268, 70, '#4a3266', 'S'); k.sofa(410, 268, 70, '#4a3266', 'S'); k.round(70, 288, 6, stone('#cdc7ba'), 7); k.round(410, 288, 6, stone('#cdc7ba'), 7);
    k.credenza('R', 150, 70, undefined, [C.gold, C.bone, C.purple]);
    k.pedestal(186, 290, C.gold, 'knot'); k.pedestal(294, 290, C.gold, 'ring');
    k.lamp(116, 262); k.lamp(364, 262); corners(k, [[30, 40], [450, 40], [30, 232], [450, 232]]);
    k.accent(240, 192, C.amber, 0.9, 46, 220);
  } },

  // Creative Studio: music, video and art for the creative director.
  spike: { floor: ['wood', '#3a2a22', null], wall: '#241a22', neon: C.magenta, build: (k) => {
    // Gold records on the back wall.
    [150, 172, 194, 286, 308, 330].forEach((x) => { const o = k.mesh(new THREE.CylinderGeometry(7, 7, 0.6, 40), GOLD); const [tx, tz] = k.T(x, 14.6); o.position.set(tx, 30, tz); o.rotation.x = Math.PI / 2; const d = k.mesh(new THREE.CylinderGeometry(2.2, 2.2, 0.8, 24), DARK); d.position.set(tx, 30, tz + 0.1); d.rotation.x = Math.PI / 2; });
    k.ownerDesk(240, 60, { rug: '#5e2449', screens: [C.magenta, C.amber, C.magenta], w: 70, light: C.magenta });
    for (let i = 0; i < 14; i += 1) k.box(210 + i * 4.3, 64, 2.4, 2.4, 0.9, glow(i % 3 ? C.amber : C.cyan, 1.8), 11.5, 0.3);
    [[194, 62], [286, 62]].forEach(([x, y]) => { k.box(x - 4, y - 4, 8, 8, 20, mat('#15151a', { r: 0.5 }), 0, 0.4); k.cyl(x, y, 2.6, 0.5, mat('#3b3742', { r: 0.3, m: 0.6 }), 20); });
    // Glass vocal booth with a microphone.
    k.box(22, 18, 68, 66, 0.6, mat('#1a2a33', { r: 0.9 }), 0, 0);
    [[22, 82, 68, 1.2], [89, 18, 1.2, 66]].forEach(([x, y, w, d]) => { const o = k.box(x, y, w, d, 36, mat('#9fe8ff', { r: 0.05, a: 0.2, env: 2 }), 0, 0); o.castShadow = false; k.box(x, y, w, d, 0.6, GOLD, 36, 0); });
    k.cyl(56, 50, 3.4, 0.5, CHROME); k.cyl(56, 50, 0.4, 20, CHROME, 0.5); k.cyl(56, 50, 1.6, 4.4, GOLD, 20.5); k.strip(24, 20, 64, 1, C.magenta, 0.7); k.accent(56, 50, C.magenta, 0.35, 24, 80);
    k.stool(44, 62, '#5e2449');
    // Filming corner: a seamless backdrop that sweeps onto the floor, softboxes, ring light and camera.
    k.box(372, 16, 84, 3, 34, mat('#d8d2c6', { r: 0.9 }), 0, 1.4); k.box(372, 18, 84, 70, 0.5, mat('#d8d2c6', { r: 0.9 }), 0, 0.2);
    [[364, 92, 0.5], [464, 92, -0.5]].forEach(([x, y, a]) => { const p = k.grp(x, y, a); k.pcyl(p, 0, 0, 0.4, 22, CHROME); k.part(p, 0, 0, 9, 2.2, 9, DARK, 20, 0.4); k.part(p, 0, -1.2, 8, 0.4, 8, glow(C.bone, 2.2), 20.5, 0); });
    k.cyl(398, 108, 0.4, 22, CHROME); const rl = k.mesh(new THREE.TorusGeometry(5.5, 1, 12, 48), glow(C.bone, 2.4)); { const [tx, tz] = k.T(398, 108); rl.position.set(tx, 26, tz); }
    k.cyl(426, 108, 0.4, 19, CHROME); k.box(421, 104.5, 10, 7, 6, DARK, 19, 0.6); k.cyl(426, 102, 2, 4, DARK, 20).rotation.x = Math.PI / 2;
    k.accent(414, 66, C.bone, 0.7, 34, 110);
    // Keyboard, guitars and vinyl.
    k.table(118, 116, 54, 13, mat('#15151a', { r: 0.4 }), 10); k.box(121, 119, 48, 7, 1, mat(C.bone, { r: 0.3 }), 10, 0.1); for (let x = 122.5; x < 168; x += 3.4) k.box(x, 119, 1.6, 4, 0.5, DARK, 11, 0); k.stool(145, 138, '#7a2f60');
    [[110, 26, C.rust], [126, 26, C.gold], [142, 26, C.cyan]].forEach(([x, y, c]) => { const p = k.grp(x, y, 'S'); p.rotation.x = -0.2; k.pcyl(p, 0, 0, 3.4, 1.4, mat(c, { r: 0.25, m: c === C.gold ? 1 : 0.2 }), 4).rotation.x = Math.PI / 2; k.pcyl(p, 0, 0, 2.6, 1.4, mat(c, { r: 0.25 }), 8).rotation.x = Math.PI / 2; k.part(p, 0, 0, 1.2, 0.8, 15, wood('#3b2a1e'), 9, 0.1); k.part(p, 0, 0, 2, 1, 3, DARK, 24, 0.2); k.part(p, 0, 1, 6, 4, 0.6, CHROME, 0, 0); });
    [[326, 30], [344, 30]].forEach(([x, y]) => { k.crate(x, y, 14, '#4a3226'); for (let i = 0; i < 9; i += 1) k.box(x + 1 + i * 1.35, y + 1, 0.9, 12, 12, mat([C.magenta, C.gold, C.cyan, C.bone, C.purple][i % 5], { r: 0.5 }), 1.5, 0); });
    // Painting corner and lounge.
    { const p = k.grp(46, 204, 0.5); p.rotation.x = -0.25; k.part(p, 0, 0, 30, 1, 24, mat(C.bone, { r: 0.9 }), 8, 0.1); k.part(p, -6, 0.7, 12, 0.3, 9, mat(C.magenta, { r: 0.8 }), 20, 0); k.part(p, 5, 0.7, 13, 0.3, 12, mat(C.gold, { r: 0.8 }), 13, 0); k.part(p, -7, 0.7, 9, 0.3, 7, mat(C.cyan, { r: 0.8 }), 11, 0); k.part(p, -11, -3, 1, 1, 30, wood('#5a3d2c'), 0, 0); k.part(p, 11, -3, 1, 1, 30, wood('#5a3d2c'), 0, 0); }
    k.stool(66, 222, '#3a2a22'); k.round(30, 232, 5, wood('#3b2a1e'), 9); [C.magenta, C.cyan, C.amber].forEach((c, i) => k.cyl(28 + i * 2.4, 231 + (i % 2) * 2, 0.9, 2, mat(c, { r: 0.4 }), 9));
    k.rug(164, 192, 152, 90, '#5e2449', C.magenta);
    k.sofa(240, 210, 86, '#7a2f60', 'S'); k.armchair(184, 244, '#7a2f60', 'E'); k.armchair(296, 244, '#7a2f60', 'W'); k.round(240, 246, 12, stone('#17161b'), 7);
    k.credenza('R', 150, 64, undefined, [C.gold, C.magenta, C.amber]); k.credenza('L', 104, 60, undefined, [C.cyan, C.gold, C.magenta]);
    k.lamp(322, 204, C.magenta); k.lamp(158, 204, C.amber); k.pedestal(110, 268, C.gold, 'knot'); k.pedestal(372, 262, C.magenta, 'gem');
    corners(k, [[452, 236], [28, 286], [452, 290]]); k.accent(240, 236, C.magenta, 0.6, 40, 160);
  } },

  // Sammie J: executive administration and the inbox.
  sammie: { floor: ['marble', '#221d2e', '#b98cf0'], wall: '#2a2238', neon: C.purple, build: (k) => {
    k.wscreen(28, 150, C.magenta, 'grid'); k.wscreen(300, 66, C.purple, 'line'); k.wscreen(376, 66, C.cyan, 'text');
    k.ownerDesk(240, 58, { rug: '#3a2548', screens: [C.magenta, C.purple], w: 54, light: C.magenta });
    k.chair(218, 100, '#5a3f8a', 'N'); k.chair(262, 100, '#5a3f8a', 'N');
    // The month planner: a long glass table of day tiles.
    k.table(190, 148, 100, 62, stone('#1c1826'), 9.5);
    for (let r = 0; r < 4; r += 1) for (let c = 0; c < 7; c += 1) { const hot = (r * 7 + c) % 5 === 0, warm = (r * 7 + c) % 9 === 3; k.box(194 + c * 13.4, 152 + r * 14.4, 11.6, 12.4, 0.3, hot ? glow((r + c) % 2 ? C.magenta : C.cyan, 1.7) : warm ? glow(C.amber, 1.5) : mat('#2f2742', { r: 0.2 }), 9.5, 0); }
    k.accent(240, 180, C.purple, 0.4, 30, 110);
    // Meeting table for four.
    k.round(372, 190, 21, stone('#2b2238'), 10); [[346, 190, 'E'], [398, 190, 'W'], [372, 164, 'S'], [372, 216, 'N']].forEach(([x, y, f]) => k.chair(x, y, '#5a3f8a', f)); k.cyl(372, 190, 3, 3, GOLD, 10, 2);
    // Lounge.
    k.rug(40, 162, 132, 96, '#3a2548', C.purple); k.sofa(106, 184, 86, '#6a3f8a', 'S'); k.round(106, 222, 11, stone('#cdc7ba'), 7); k.armchair(56, 222, '#6a3f8a', 'E'); k.armchair(156, 222, '#6a3f8a', 'W');
    // Sorting trays and the mail trolley.
    k.table(192, 252, 96, 20, stone('#2a2236'), 10); [C.magenta, C.purple, C.cyan, C.amber, C.bone].forEach((c, i) => { k.box(197 + i * 18, 255, 14, 13, 2.4, mat(c, { r: 0.5 }), 10, 0.4); k.box(198.5 + i * 18, 256.5, 11, 10, 0.6, mat(C.bone, { r: 0.9 }), 11.6, 0); });
    k.box(304, 250, 30, 16, 9, mat('#2a2236', { r: 0.4 }), 3, 0.6); [[306, 252], [331, 252], [306, 264], [331, 264]].forEach(([x, y]) => k.cyl(x, y, 1.4, 3, CHROME)); for (let i = 0; i < 7; i += 1) k.box(307 + i * 3.6, 252, 2.4, 12, 6, mat(i % 2 ? C.bone : '#e7c9f0', { r: 0.9 }), 9, 0.1);
    k.credenza('L', 56, 90, undefined, [C.bone, C.magenta, C.purple, C.cyan]); k.credenza('R', 56, 90, undefined, [C.bone, C.amber, C.purple]);
    k.lamp(48, 176, C.magenta); k.lamp(164, 176, C.magenta); k.pedestal(436, 258, C.magenta, 'orb'); k.pedestal(36, 280, C.gold, 'knot');
    corners(k, [[30, 40], [450, 40], [450, 290], [150, 290]]); k.accent(372, 190, C.amber, 0.5, 40, 130);
  } },

  // Finance Office: a private bank for the financial advisor.
  moneybagyo: { floor: ['marble', '#18211c', '#d4b46a'], wall: '#1e2a24', neon: C.gold, build: (k) => {
    // Vault door in the back wall.
    { const [tx, tz] = k.T(240, 14.4); const d = (r, t, m, z) => { const o = k.mesh(new THREE.CylinderGeometry(r, r, t, 64), m); o.position.set(tx, 23, tz + z); o.rotation.x = Math.PI / 2; return o; };
      d(21, 1.6, DARK, 0); d(19, 2.4, GOLD, 0.8); d(15, 3, mat('#5a4c33', { r: 0.3, m: 1 }), 1.4); d(11, 3.6, GOLD, 2); d(3.4, 5, CHROME, 2.6);
      for (let a = 0; a < 6; a += 1) { const s = k.mesh(new THREE.BoxGeometry(1.2, 20, 1.2), CHROME); s.position.set(tx, 23, tz + 4.4); s.rotation.z = (a * Math.PI) / 3; } }
    k.accent(240, 40, C.amber, 0.7, 30, 110);
    [44, 104, 332, 392].forEach((x, i) => k.wscreen(x, 46, i % 2 ? C.green : C.amber, i % 2 ? 'line' : 'bars'));
    k.ownerDesk(240, 92, { rug: '#1f3d2e', screens: [C.amber, C.green, C.amber], w: 62, top: stone('#101412') });
    k.chair(216, 136, '#2f5a44', 'N'); k.chair(264, 136, '#2f5a44', 'N');
    // Glass cases of gold bars.
    [[52, 150], [52, 206], [394, 150], [394, 206]].forEach(([x, y]) => { k.glassCase(x, y, 34, 24, () => k.goldBars(x + 7, y + 7)); });
    // Cash counting table and a balance scale.
    k.table(92, 66, 50, 18, stone('#101412'), 10); for (let i = 0; i < 6; i += 1) { k.box(96 + i * 7.4, 69, 6, 11, 1.6 + (i % 3) * 1.2, mat('#3f8a58', { r: 0.8 }), 10, 0.1); k.box(96 + i * 7.4, 73, 6, 2.4, 0.3, mat(C.bone, { r: 0.8 }), 11.6 + (i % 3) * 1.2, 0); }
    k.table(338, 66, 50, 18, stone('#101412'), 10); k.cyl(363, 75, 2.6, 0.6, GOLD, 10); k.cyl(363, 75, 0.4, 9, GOLD, 10.6); k.box(350, 74.6, 26, 0.8, 0.6, GOLD, 19, 0); [351, 375].forEach((x) => { k.cyl(x, 75, 4, 0.5, GOLD, 15); k.sph(x, 75, 1.6, GOLD, 16.6); });
    // Client lounge.
    k.rug(170, 192, 140, 86, '#1f3d2e'); k.sofa(240, 210, 86, '#2f5a44', 'S'); k.armchair(190, 246, '#2f5a44', 'E'); k.armchair(290, 246, '#2f5a44', 'W'); k.round(240, 248, 11, stone('#cdc7ba'), 7);
    // Wall of safe-deposit boxes.
    ['L', 'R'].forEach((s) => { const x = s === 'L' ? 7 : 464; k.box(x, 46, 9, 90, 30, mat('#2a2f2b', { r: 0.3, m: 0.8 }), 0, 0.2); for (let y = 49; y < 132; y += 7) for (let h = 3; h < 28; h += 6.5) k.box(s === 'L' ? x + 8.8 : x - 0.3, y, 0.5, 5.6, 5, GOLD, h, 0.1); });
    k.lamp(162, 204); k.lamp(318, 204); k.pedestal(126, 280, C.gold, 'knot'); k.pedestal(354, 280, C.gold, 'gem');
    corners(k); k.accent(240, 232, C.amber, 0.6, 44, 170);
  } },

  // Intelligence Bureau: research.
  scouty: { floor: ['tile', '#1a1f33', '#1e2440'], wall: '#1c2136', neon: C.cyan, build: (k) => {
    k.bookcase(24, 140, ['#7a6c96', '#3a3352', C.cyan, C.bone, '#5a4f72']); k.bookcase(316, 140, [C.cyan, '#3a3352', '#7a6c96', C.bone]);
    k.wscreen(172, 58, C.purple, 'map'); k.wscreen(250, 58, C.cyan, 'line');
    k.ownerDesk(240, 68, { rug: '#262a40', screens: [C.cyan, C.purple, C.cyan], w: 64, light: C.cyan });
    // Round hologram map table.
    k.round(240, 198, 30, stone('#20243a'), 10); k.cyl(240, 198, 24, 0.4, glow('#0b5a70', 1.2), 10); k.ring(240, 198, 34, C.cyan, 1.6, 0.4);
    { const [tx, tz] = k.T(240, 198); const gl = k.mesh(new THREE.SphereGeometry(13, 24, 14), new THREE.MeshBasicMaterial({ color: C.cyan, wireframe: true, transparent: true, opacity: 0.35 })); gl.position.set(tx, 26, tz); gl.castShadow = false;
      for (let i = 0; i < 40; i += 1) { const a = rnd() * 6.28, b = rnd() * 3.14; const p = k.mesh(new THREE.SphereGeometry(0.5, 6, 6), glow(i % 4 ? C.cyan : C.magenta, 3)); p.position.set(tx + Math.sin(b) * Math.cos(a) * 13, 26 + Math.cos(b) * 13, tz + Math.sin(b) * Math.sin(a) * 13); p.castShadow = false; } }
    k.accent(240, 198, C.cyan, 0.8, 30, 140);
    [[200, 198, 'E'], [280, 198, 'W'], [240, 158, 'S'], [240, 238, 'N']].forEach(([x, y, f]) => k.chair(x, y, '#3a3352', f));
    // Observatory corner: telescope on a tripod on a star-map rug.
    k.rug(376, 140, 78, 62, '#101830', C.cyan);
    { const [tx, tz] = k.T(408, 176); [0, 2.1, 4.2].forEach((a) => { const l = k.mesh(new THREE.CylinderGeometry(0.4, 0.4, 20, 8), CHROME); l.position.set(tx + Math.cos(a) * 4, 9, tz + Math.sin(a) * 4); l.rotation.set(Math.sin(a) * 0.4, 0, -Math.cos(a) * 0.4); });
      const tube = k.mesh(new THREE.CylinderGeometry(3, 2.2, 34, 32), mat('#e8e3d8', { r: 0.25 })); tube.position.set(tx + 6, 24, tz - 6); tube.rotation.set(-0.7, 0, -0.8);
      const rim = k.mesh(new THREE.CylinderGeometry(3.3, 3.3, 3, 32), GOLD); rim.position.set(tx + 15.5, 33.5, tz - 15.5); rim.rotation.set(-0.7, 0, -0.8); }
    // Evidence table: pinned notes joined by string.
    k.table(46, 116, 78, 42, wood('#5a4636'), 10);
    const pins = [[56, 124], [80, 121], [106, 127], [62, 143], [90, 145], [110, 142]]; pins.forEach(([x, y], i) => k.box(x, y, 9, 7, 0.3, mat([C.bone, C.amber, C.bone, C.cyan, C.bone, C.magenta][i], { r: 0.9 }), 10, 0));
    [[0, 1], [1, 2], [1, 3], [2, 4], [4, 5]].forEach(([a, b]) => { const [x0, y0] = pins[a], [x1, y1] = pins[b]; const len = Math.hypot(x1 - x0, y1 - y0); const o = k.mesh(new THREE.BoxGeometry(len, 0.3, 0.4), glow(C.magenta, 1.4)); const [tx, tz] = k.T((x0 + x1) / 2 + 4.5, (y0 + y1) / 2 + 3.5); o.position.set(tx, 10.6, tz); o.rotation.y = -Math.atan2(y1 - y0, x1 - x0); o.castShadow = false; });
    k.chair(85, 168, '#3a3352', 'N');
    // Reading nook.
    k.rug(322, 226, 120, 70, '#262a40', C.cyan); k.sofa(382, 246, 76, '#3a3352', 'S'); k.round(382, 278, 9, stone('#cdc7ba'), 7); k.lamp(432, 240, C.cyan);
    k.armchair(70, 252, '#3a3352', 'E'); k.round(96, 270, 7, stone('#20243a'), 8); k.lamp(40, 232, C.cyan);
    k.credenza('R', 60, 60, undefined, ['#7a6c96', C.cyan, C.bone]); k.credenza('L', 180, 40, undefined, ['#7a6c96', C.purple, C.bone]);
    k.pedestal(150, 62, C.cyan, 'orb'); k.pedestal(330, 62, C.purple, 'gem'); corners(k, [[30, 290], [450, 300], [200, 290]]);
  } },

  // Maker Factory: products.
  malik: { floor: ['concrete', '#3a3938', null], wall: '#2c2826', neon: C.rust, build: (k) => {
    k.bookcase(24, 150, [C.rust, C.cyan, C.amber, C.bone, '#55515e'], wood('#3a2c26'));
    // Materials wall.
    for (let i = 0; i < 12; i += 1) k.box(300 + i * 12.6, 14, 10, 1.2, 22, mat([C.rust, '#7a3a30', C.gold, '#2e4a5a', C.bone, '#3a3842'][i % 6], { r: [0.3, 0.9, 0.25, 0.5, 0.8, 0.4][i % 6], m: i % 6 === 2 ? 1 : 0 }), 14, 0.2);
    k.ownerDesk(110, 78, { rug: '#3a2c26', screens: [C.cyan, C.amber], w: 54, light: C.amber, kind: 'line' });
    k.box(120, 82, 14, 9, 0.2, mat(C.bone, { r: 0.9 }), 11.5, 0);
    // 3D printers.
    [200, 232, 264].forEach((x, i) => { k.box(x, 40, 24, 24, 4, DARK, 0, 0.5); [[x, 40], [x + 22, 40], [x, 62], [x + 22, 62]].forEach(([px, py]) => k.box(px, py, 2, 2, 24, mat(C.rust, { r: 0.3, m: 0.6 }), 4, 0)); k.box(x, 40, 24, 24, 2, mat(C.rust, { r: 0.3, m: 0.6 }), 28, 0.3); k.box(x + 4, 44, 16, 16, 0.5, glow(C.cyan, 1.2), 4, 0); k.box(x + 8, 48, 8, 8, 4 + i * 3, mat([C.cyan, C.rust, C.amber][i], { r: 0.4 }), 4.5, 0.6); k.box(x + 2, 50, 20, 2, 2, CHROME, 18 - i * 3, 0); });
    k.accent(244, 52, C.cyan, 0.5, 26, 100);
    // Prototype bench with a robot arm.
    k.table(190, 146, 100, 26, mat('#3b3a3f', { r: 0.3, m: 0.6 }), 11); k.box(200, 152, 14, 10, 4, mat(C.cyan, { r: 0.4 }), 11, 0.6); k.box(220, 153, 9, 9, 6, mat(C.amber, { r: 0.4 }), 11, 0.6); k.box(236, 155, 12, 2, 0.6, CHROME, 11, 0);
    { const [tx, tz] = k.T(268, 159); k.cyl(268, 159, 5, 2, DARK, 11); const a1 = k.mesh(new THREE.CylinderGeometry(1.4, 1.4, 16, 16), mat(C.rust, { r: 0.3, m: 0.4 })); a1.position.set(tx - 3, 20, tz); a1.rotation.z = 0.4; const j = k.mesh(new THREE.SphereGeometry(2, 16, 12), CHROME); j.position.set(tx - 6.2, 27.4, tz); const a2 = k.mesh(new THREE.CylinderGeometry(1.1, 1.1, 16, 16), mat(C.rust, { r: 0.3, m: 0.4 })); a2.position.set(tx - 13, 25, tz); a2.rotation.z = -1.2; const h = k.mesh(new THREE.BoxGeometry(3, 4, 3), CHROME); h.position.set(tx - 20, 21, tz); }
    k.chair(240, 184, '#55515e', 'N');
    // Conveyor with finished boxes.
    k.box(390, 56, 26, 210, 8, DARK, 0, 0.4); k.box(392, 58, 22, 206, 0.6, mat('#26262c', { r: 0.6 }), 8, 0); for (let y = 60; y < 262; y += 8) k.box(392, y, 22, 1, 0.3, CHROME, 8.5, 0); k.box(390, 56, 1, 210, 1.6, mat(C.rust, { r: 0.3, m: 0.6 }), 8, 0); k.box(415, 56, 1, 210, 1.6, mat(C.rust, { r: 0.3, m: 0.6 }), 8, 0);
    [72, 110, 148, 186, 224].forEach((y, i) => k.crate(396, y, 14, [C.rust, C.cyan, C.amber][i % 3], 8.7));
    // Pallets of boxed stock.
    [[428, 96], [428, 150], [428, 204]].forEach(([x, y], i) => { k.box(x - 2, y - 2, 30, 32, 1.6, wood('#6a4a36'), 0, 0); k.crate(x, y, 13, C.rust, 1.6); k.crate(x + 13, y, 13, [C.cyan, C.amber, C.bone][i], 1.6); k.crate(x, y + 14, 13, '#7a3a30', 1.6); k.crate(x + 13, y + 14, 13, C.rust, 1.6); k.crate(x + 6, y + 6, 13, [C.amber, C.bone, C.cyan][i], 12.2); });
    // Showroom rug with finished products on plinths.
    k.rug(54, 196, 124, 78, '#3a2c26', C.rust); [[70, 212, C.cyan, 'gem'], [116, 212, C.rust, 'orb'], [162, 212, C.amber, 'knot'], [93, 250, C.bone, 'ring'], [139, 250, C.cyan, 'orb']].forEach(([x, y, c, kd]) => k.pedestal(x, y, c, kd)); k.accent(116, 232, C.amber, 0.6, 36, 120);
    // Product photo set.
    k.box(292, 208, 56, 3, 26, mat('#d8d2c6', { r: 0.9 }), 0, 1.2); k.box(292, 210, 56, 44, 0.5, mat('#d8d2c6', { r: 0.9 }), 0, 0.2); k.box(313, 226, 13, 13, 9, mat(C.cyan, { r: 0.3 }), 0.5, 1); [[284, 258, 0.5], [356, 258, -0.5]].forEach(([x, y, a]) => { const p = k.grp(x, y, a); k.pcyl(p, 0, 0, 0.4, 20, CHROME); k.part(p, 0, 0, 9, 2, 8, DARK, 18, 0.4); k.part(p, 0, -1.1, 8, 0.4, 7, glow(C.bone, 2.2), 18.5, 0); }); k.accent(320, 232, C.bone, 0.5, 30, 90);
    // Sketch table.
    k.table(296, 116, 66, 20, mat('#3b3a3f', { r: 0.4 }), 10); [[300, 119, C.bone], [320, 119, '#bfe9ff'], [340, 119, C.bone]].forEach(([x, y, c]) => { k.box(x, y, 16, 12, 0.2, mat(c, { r: 0.9 }), 10, 0); k.box(x + 3, y + 3, 9, 0.8, 0.1, mat(C.rust, {}), 10.2, 0); });
    k.credenza('L', 130, 56, wood('#3a2c26'), [C.rust, C.cyan, C.amber, C.bone]); corners(k, [[452, 36], [30, 292], [452, 292], [220, 292]]);
  } },

  // Newsroom: AI news.
  claudy: { floor: ['tile', '#1c1930', '#211d38'], wall: '#1e1b30', neon: C.purple, build: (k) => {
    for (let i = 0; i < 7; i += 1) { k.wscreen(26 + i * 24, 21, [C.cyan, C.purple, C.magenta, '#7FEFFF'][i % 4], ['text', 'bars', 'line', 'map'][i % 4]); k.wscreen(288 + i * 24, 21, [C.purple, C.cyan, '#7FEFFF', C.magenta][i % 4], ['line', 'text', 'map', 'bars'][i % 4]); }
    // The anchor desk on a lit stage.
    k.cyl(240, 86, 62, 1.6, mat('#15131f', { r: 0.25 }), 0, 62, 80); k.ring(240, 86, 62.5, C.purple, 2.2, 0.5); k.ring(240, 86, 50, C.cyan, 1.2, 0.3).position.y = 1.9;
    k.exec(240, 72, '#1c1c22', 'S'); k.desk(240, 88, 80, 15, { top: stone('#22203a') }); k.box(200, 95.6, 80, 0.5, 1.2, glow(C.cyan, 2), 3, 0); k.box(236, 84, 8, 5, 0.3, mat(C.bone, { r: 0.9 }), 11.5, 0);
    k.monitor(226, 92, C.cyan, 9, 'N', 'text'); k.monitor(254, 92, C.purple, 9, 'N', 'line'); k.accent(240, 80, C.bone, 0.8, 44, 130);
    // Three cameras on tripods facing the desk.
    [[190, 150, 0.5], [240, 162, 0], [290, 150, -0.5]].forEach(([x, y, a]) => { const p = k.grp(x, y, Math.PI + a); k.pcyl(p, 0, 0, 0.5, 18, CHROME); k.pcyl(p, 0, 0, 4, 0.5, DARK); k.part(p, 0, 0, 7, 12, 7, DARK, 18, 0.8); k.pcyl(p, 0, 7, 2.6, 4, DARK, 19.5).rotation.x = Math.PI / 2; k.part(p, 0, -6.2, 5, 0.4, 4, glow(C.magenta, 1.4), 20, 0); });
    // Globe hologram.
    k.cyl(86, 196, 13, 3, DARK, 0); k.ring(86, 196, 15, C.cyan, 2, 0.4); { const [tx, tz] = k.T(86, 196); const s = k.mesh(new THREE.SphereGeometry(13, 20, 12), new THREE.MeshBasicMaterial({ color: C.cyan, wireframe: true, transparent: true, opacity: 0.5 })); s.position.set(tx, 20, tz); s.castShadow = false; const c = k.mesh(new THREE.SphereGeometry(11.6, 24, 16), mat('#0c2a3a', { r: 0.2, a: 0.6 })); c.position.set(tx, 20, tz); c.castShadow = false; } k.accent(86, 196, C.cyan, 0.6, 30, 110);
    // Server racks.
    [140, 172, 204, 236].forEach((y) => { k.box(424, y, 26, 26, 34, mat('#14161c', { r: 0.3, m: 0.5 }), 0, 0.5); for (let h = 4; h < 32; h += 4) { k.box(423.6, y + 3, 0.5, 20, 0.7, glow(h % 8 ? C.cyan : C.magenta, 1.8), h, 0); } k.box(426, y + 2, 22, 22, 0.4, mat('#0c0c12', { r: 0.4 }), 34, 0); k.box(428, y + 4, 4, 1, 0.3, glow(C.cyan, 2), 34.4, 0); k.box(428, y + 8, 4, 1, 0.3, glow(C.magenta, 2), 34.4, 0); });
    // Edit bay.
    k.table(36, 244, 84, 18, stone('#22203a'), 10); [46, 62, 78, 94, 110].forEach((x, i) => k.monitor(x, 250, [C.cyan, C.magenta, C.purple, C.cyan, C.magenta][i], 11, 'S', ['line', 'text', 'bars', 'map', 'text'][i])); k.chair(64, 274, '#3a3655', 'N'); k.chair(96, 274, '#3a3655', 'N');
    // Green room.
    k.rug(166, 226, 148, 72, '#2a2640', C.purple); k.sofa(240, 244, 96, '#3a3655', 'S'); k.round(240, 280, 9, stone('#cdc7ba'), 7); k.armchair(182, 272, '#3a3655', 'E'); k.armchair(298, 272, '#3a3655', 'W');
    // Headline table with tablets.
    k.table(326, 104, 70, 18, stone('#22203a'), 10); [332, 352, 372].forEach((x, i) => k.box(x, 107, 14, 10, 0.4, glow([C.magenta, C.cyan, C.purple][i], 1.2), 10, 0.1));
    k.credenza('L', 56, 70, undefined, [C.gold, C.cyan, C.purple]); k.lamp(158, 236, C.cyan); k.lamp(322, 236, C.cyan); k.pedestal(60, 140, C.cyan, 'gem'); k.pedestal(380, 280, C.gold, 'knot');
    corners(k, [[30, 40], [450, 40], [30, 296], [450, 296]]);
  } },

  // BLANDSHEEP Store: a luxury streetwear boutique.
  blandsheep: { floor: ['marble', '#1c201c', '#8fe07a'], wall: '#1c221c', neon: C.green, build: (k) => {
    // Sneaker wall.
    k.box(26, 14, 164, 6, 34, mat('#101310', { r: 0.4 }), 0, 0.2); for (let r = 0; r < 3; r += 1) { k.box(28, 19.6, 160, 0.5, 0.4, glow(C.green, 1.4), 9 + r * 9, 0); for (let i = 0; i < 13; i += 1) { const c = [C.bone, C.green, C.gold, '#3a3842'][(i + r) % 4]; k.box(31 + i * 12, 15.5, 8, 4, 2.6, mat(c, { r: 0.5 }), 9.6 + r * 9, 0.9); k.box(31 + i * 12, 15.5, 3.4, 4, 4, mat(c, { r: 0.5 }), 9.6 + r * 9, 0.9); } }
    k.wscreen(290, 70, C.green, 'grid');
    // Fitting room with a curtain and a mirror.
    k.box(392, 16, 64, 2, 36, mat('#252a25', { r: 0.7 }), 0, 0); k.box(390, 16, 2, 54, 36, mat('#252a25', { r: 0.7 }), 0, 0); for (let x = 394; x < 454; x += 4) k.cyl(x + 2, 68, 2, 32, mat(x % 8 ? '#2f6a40' : '#3f8a52', { r: 0.95 }), 0); k.box(392, 67, 64, 1, 1, GOLD, 34, 0);
    k.box(374, 28, 2, 26, 30, GOLD, 0, 0.3); k.box(376.1, 30, 0.3, 22, 26, mat('#cfe9f5', { r: 0.02, m: 1, env: 2 }), 2, 0);
    // The oni: a glowing floor inlay ringed in light.
    k.ring(240, 178, 46, C.green, 2.4, 0.6); k.ring(240, 178, 42, C.gold, 1.2, 0.3);
    const oni = ['..o......o..', '.oo......oo.', '.gggggggggg.', 'gggggggggggg', 'ggkkggggkkgg', 'ggwkggggwkgg', 'gggggddggggg', 'ggggggggggg.', '.gwgwwwwgwg.', '..gggggggg..'];
    const oc = { g: '#2f9a4a', d: '#1c5a30', o: C.gold, k: '#0c0c10', w: C.bone };
    oni.forEach((row, ry) => [...row].forEach((ch, rx) => { if (oc[ch]) k.box(207 + rx * 5.5, 150 + ry * 5.5, 5.3, 5.3, 0.5, ch === 'o' ? GOLD : mat(oc[ch], { r: 0.25 }), 0, 0.1).castShadow = false; }));
    k.accent(240, 178, C.green, 0.8, 36, 130);
    // Clothing racks.
    [[48, 112], [48, 196], [358, 112], [358, 196]].forEach(([x, y], i) => k.rack(x, y, 74, [[C.black, C.gold, '#3fae5a', C.bone, '#2a2830', C.rust], [C.bone, '#3fae5a', C.black, C.gold]][i % 2]));
    // Dress forms on lit plinths (torsos on stands, not people).
    [[156, 104, C.black], [324, 104, '#3fae5a'], [156, 248, C.gold], [324, 248, C.bone]].forEach(([x, y, c]) => { k.cyl(x, y, 9, 2, stone('#cdc7ba'), 0); k.ring(x, y, 9.4, C.bone, 1.4, 0.3); const g2 = k.grp(x, y, 'S'); g2.position.y = 2; g2.add(new THREE.Group()); k.dressForm(x, y, c); k.accent(x, y + 6, C.bone, 0.3, 30, 70); });
    // Folded tees on a marble table, shoe bench, jewellery case.
    k.table(192, 60, 96, 20, stone('#cdc7ba'), 10); for (let i = 0; i < 7; i += 1) { const c = [C.black, '#3fae5a', C.gold, C.bone, '#2a2830', C.rust, '#3fae5a'][i]; for (let s = 0; s < 2 + (i % 2); s += 1) k.box(196 + i * 13, 64, 10, 12, 1.2, mat(c, { r: 0.95 }), 10 + s * 1.2, 0.4); }
    k.box(50, 250, 66, 12, 6, leather('#22332a'), 0, 1); for (let i = 0; i < 5; i += 1) { const c = [C.bone, C.green, C.gold, C.bone, '#3fae5a'][i]; k.box(54 + i * 12.4, 252, 9, 4, 2.4, mat(c, { r: 0.5 }), 6, 0.8); k.box(54 + i * 12.4, 252, 4, 4, 4, mat(c, { r: 0.5 }), 6, 0.8); }
    k.glassCase(362, 248, 66, 18, () => { for (let i = 0; i < 6; i += 1) { const o = k.mesh(new THREE.TorusGeometry(2, 0.6, 10, 24), i % 2 ? GOLD : CHROME); const [tx, tz] = k.T(371 + i * 9.6, 257); o.position.set(tx, 9.4, tz); o.rotation.x = Math.PI / 2; } });
    // Cash desk by the door for the shop keeper.
    k.ownerDesk(240, 262, { rug: '#22332a', screens: [C.green], w: 48, light: C.green, kind: 'text' });
    k.sofa(330, 44, 56, '#22332a', 'S'); k.credenza('L', 136, 50, wood('#252a25'), [C.bone, C.green, C.gold]); k.credenza('R', 136, 50, wood('#252a25'), [C.gold, C.bone, C.green]);
    corners(k, [[30, 60], [30, 296], [452, 296], [452, 96]]);
  } },

  // Ramen Shop: where the whole team debriefs at night.
  ramen: { floor: ['wood', '#4a3426', null], wall: '#2a2522', neon: C.amber, build: (k) => {
    // Open kitchen along the back wall.
    k.box(24, 14, 432, 14, 11, mat('#8a8f96', { r: 0.25, m: 1 }), 0, 0.3); [58, 108, 158, 322, 372, 422].forEach((x, i) => { k.cyl(x, 21, 5, 4.4, mat('#22222a', { r: 0.3, m: 0.8 }), 11); k.cyl(x, 21, 4.4, 0.3, mat(i % 2 ? '#c9622f' : '#e8b86a', { r: 0.4 }), 15); }); k.box(214, 16, 52, 10, 1, wood('#6a4a36'), 11, 0.3); for (let x = 218; x < 262; x += 7) k.box(x, 18, 5, 6, 1.6, mat(x % 2 ? '#3fae5a' : C.bone, { r: 0.7 }), 12, 0.5);
    k.box(24, 14, 432, 3, 2, glow(C.amber, 1.4), 30, 0);
    // Counter with stools and bowls.
    k.box(36, 52, 408, 13, 12, wood('#5a3d2c'), 0, 0.4); k.box(34, 50, 412, 16, 1.2, wood('#8a6244'), 12, 0.4); k.box(36, 64.6, 408, 0.5, 1, glow(C.amber, 1.6), 1, 0);
    for (let x = 60; x <= 420; x += 30) { k.stool(x, 78, '#873E35'); k.cyl(x, 58, 3.4, 2, mat(C.bone, { r: 0.3 }), 13.2, 2.2); k.cyl(x, 58, 3, 0.3, mat('#d9963f', { r: 0.4 }), 14.9); }
    [70, 240, 410].forEach((x) => { const [tx, tz] = k.T(x, 58); const o = k.mesh(new THREE.SphereGeometry(4, 20, 14), glow('#ff8a3a', 2.2)); o.position.set(tx, 34, tz); o.scale.y = 1.25; o.castShadow = false; k.accent(x, 58, C.amber, 0.45, 30, 110); });
    // The big debrief table.
    k.rug(124, 134, 232, 108, '#5a2a22', C.amber); k.table(160, 174, 160, 26, wood('#3b2a22'), 10.5); k.box(166, 186.5, 148, 1, 0.3, glow(C.amber, 1.4), 10.5, 0);
    for (let i = 0; i < 5; i += 1) { k.chair(176 + i * 32, 164, '#873E35', 'S'); k.chair(176 + i * 32, 210, '#873E35', 'N'); [180, 194].forEach((y) => { k.cyl(176 + i * 32, y, 3, 1.8, mat(C.bone, { r: 0.3 }), 10.5, 2); k.cyl(176 + i * 32, y, 2.6, 0.3, mat('#d9963f', { r: 0.4 }), 12.1); }); }
    k.chair(150, 187, '#873E35', 'E'); k.chair(330, 187, '#873E35', 'W'); k.accent(240, 187, C.amber, 1, 44, 200);
    // Booths at the sides.
    [[40, 122], [40, 196], [404, 122], [404, 196]].forEach(([x, y]) => { k.table(x + 6, y + 12, 24, 16, wood('#3b2a22'), 10); k.sofa(x + 18, y + 2, 30, '#873E35', 'S'); k.sofa(x + 18, y + 38, 30, '#873E35', 'N'); });
    // Paper lanterns.
    [[110, 112], [370, 112], [110, 250], [370, 250]].forEach(([x, y]) => { k.cyl(x, y, 1.6, 0.5, DARK); k.cyl(x, y, 0.3, 16, DARK, 0.5); k.cyl(x, y, 3.4, 8, glow('#ff5a3a', 2), 16, 3.4); k.accent(x, y, '#ff7a4a', 0.3, 20, 80); });
    // Host desk by the door, waiting bench, bonsai, sake wall.
    k.ownerDesk(150, 268, { rug: '#5a2a22', screens: [C.amber], w: 38, light: C.amber, kind: 'text', base: wood('#3b2a22') });
    k.sofa(320, 284, 80, '#873E35', 'S'); k.pedestal(384, 284, C.green, 'orb'); k.pedestal(90, 290, C.green, 'orb');
    k.credenza('L', 96, 22, wood('#4a3226'), [C.bone, C.amber]); k.credenza('R', 96, 22, wood('#4a3226'), [C.bone, C.amber]);
    corners(k, [[30, 296], [452, 296]]);
  } },

  // Arcade.
  arcade: { floor: ['tile', '#1e1a2c', '#28203a'], wall: '#1c1826', neon: C.magenta, build: (k) => {
    for (let i = 0; i < 9; i += 1) { k.cabinetArcade(46 + i * 20, 26, [C.magenta, C.cyan, C.purple][i % 3], 'S'); k.cabinetArcade(274 + i * 20, 26, [C.cyan, C.magenta, C.amber][i % 3], 'S'); }
    for (let i = 0; i < 5; i += 1) { k.cabinetArcade(18, 100 + i * 28, [C.cyan, C.magenta][i % 2], 'E'); k.cabinetArcade(462, 100 + i * 28, [C.magenta, C.cyan][i % 2], 'W'); }
    k.strip(30, 44, 420, 1, C.magenta, 0.05, 1.6);
    // Pool table.
    k.box(204, 76, 72, 40, 9, wood('#4a2a1e'), 1.5, 1); k.box(208, 80, 64, 32, 0.4, mat('#1f7a52', { r: 0.95 }), 10.5, 0); [[206, 78], [238, 78], [270, 78], [206, 110], [238, 110], [270, 110]].forEach(([x, y]) => k.cyl(x + 1.5, y + 1.5, 1.6, 0.5, DARK, 10.5)); [[226, 96, C.bone], [252, 94, C.magenta], [256, 98, C.amber], [258, 92, C.cyan], [262, 96, C.red]].forEach(([x, y, c]) => k.sph(x, y, 1, mat(c, { r: 0.1 }), 11.9));
    [[206, 78], [274, 78], [206, 114], [274, 114]].forEach(([x, y]) => k.box(x - 1, y - 1, 2.4, 2.4, 1.6, GOLD, 0, 0)); k.accent(240, 96, C.bone, 0.6, 34, 90);
    // Air hockey and a dance pad.
    k.box(118, 150, 72, 38, 9, mat('#161822', { r: 0.3 }), 1.5, 1.4); k.box(121, 153, 66, 32, 0.4, glow('#1e6a80', 0.9), 10.5, 0); k.box(153.5, 153, 0.8, 32, 0.2, glow(C.bone, 1.4), 10.9, 0); k.cyl(140, 169, 1.6, 0.6, glow(C.magenta, 2), 10.9); k.cyl(128, 162, 2.4, 1.4, mat(C.cyan, { r: 0.3 }), 10.9); k.cyl(180, 174, 2.4, 1.4, mat(C.magenta, { r: 0.3 }), 10.9);
    k.box(288, 144, 78, 50, 2, DARK, 0, 0.5); for (let i = 0; i < 3; i += 1) for (let j = 0; j < 2; j += 1) k.box(293 + i * 23, 149 + j * 21, 21, 19, 0.4, glow([C.magenta, C.cyan, C.amber, C.purple, C.cyan, C.magenta][i + j * 3], 1.5), 2, 0.2); k.fscreen(327, 138, 40, C.magenta, 'bars', 'S');
    // Claw machines and racing seats.
    [[78, 116], [102, 116]].forEach(([x, y], i) => { k.box(x - 8, y - 8, 16, 16, 12, mat('#3a2548', { r: 0.4 }), 0, 0.5); const gl = k.box(x - 7, y - 7, 14, 14, 16, mat('#bfefff', { r: 0.05, a: 0.18, env: 2 }), 12, 0.2); gl.castShadow = false; k.box(x - 8, y - 8, 16, 16, 2.4, mat('#3a2548', { r: 0.4 }), 28, 0.4); k.box(x - 8, y + 7.6, 16, 0.6, 1.6, glow(i ? C.cyan : C.magenta, 2), 28.4, 0); [[-3, -2, C.magenta], [2, 1, C.amber], [3, -3, C.cyan], [-2, 3, C.bone], [0, 0, C.purple]].forEach(([dx, dy, c]) => k.sph(x + dx, y + dy, 2.2, mat(c, { r: 0.8 }), 14)); });
    [[76, 256], [106, 256]].forEach(([x, y]) => { k.box(x - 9, y - 14, 18, 3, 16, DARK, 0, 0.4); const s = k.mesh(new THREE.PlaneGeometry(16, 10), k.screenMat(C.cyan, 'line')); const [tx, tz] = k.T(x, y - 12.3); s.position.set(tx, 12, tz); k.box(x - 5, y, 10, 10, 4, leather(C.red), 2, 1); k.box(x - 5, y + 8, 10, 3, 14, leather(C.red), 2, 1); k.cyl(x, y - 6, 2.6, 1, DARK, 9).rotation.x = Math.PI / 2; });
    // Lounge and prize counter.
    k.rug(176, 214, 128, 60, '#3a2548', C.magenta); k.sofa(240, 232, 96, '#5a2f6a', 'S'); k.round(240, 260, 9, stone('#17161b'), 7); k.armchair(186, 256, '#5a2f6a', 'E'); k.armchair(294, 256, '#5a2f6a', 'W');
    k.ownerDesk(388, 262, { rug: '#3a2548', screens: [C.magenta], w: 46, light: C.magenta, kind: 'grid' });
    k.box(440, 236, 14, 56, 30, mat('#17171f', { r: 0.4 }), 0, 0.3); for (let h = 6; h < 28; h += 8) for (let y = 240; y < 288; y += 8) k.sph(446, y, 2.4, mat([C.magenta, C.cyan, C.amber, C.purple][(y + h) % 4], { r: 0.7 }), h + 2.4);
    k.ring(240, 168, 100, C.magenta, 1.2, 0.35); k.ring(240, 168, 104, C.cyan, 1, 0.3); corners(k, [[30, 296], [150, 296], [330, 296]]);
  } },

  // Repair Workshop.
  workshop: { floor: ['concrete', '#34363b', null], wall: '#2a2c30', neon: C.amber, build: (k) => {
    // Tool wall.
    k.box(28, 14, 154, 1.4, 26, mat('#3a352d', { r: 0.8 }), 8, 0); for (let i = 0; i < 22; i += 1) k.box(32 + i * 6.8, 15.4, 2.6, 0.8, 7 + (i % 4) * 4, i % 2 ? GOLD : CHROME, 30 - 7 - (i % 4) * 4, 0.3);
    k.wscreen(320, 70, C.cyan, 'line');
    // Lift pad with hazard stripes and a hover car raised on it.
    k.box(166, 120, 148, 98, 1, mat('#2a2c32', { r: 0.5, m: 0.4 }), 0, 0.3); for (let x = 168; x < 310; x += 12) { k.strip(x, 121, 6, 2, C.amber, 1, 1.6); k.strip(x, 215, 6, 2, C.amber, 1, 1.6); } k.strip(166, 120, 1.6, 98, C.amber, 1, 1.6); k.strip(312.4, 120, 1.6, 98, C.amber, 1, 1.6);
    [[196, 138], [276, 138], [196, 192], [276, 192]].forEach(([x, y]) => { k.cyl(x, y, 3.6, 12, CHROME, 1); k.cyl(x, y, 5, 1, mat(C.amber, { r: 0.4 }), 1); });
    k.box(190, 148, 100, 42, 5, mat('#1a1b22', { r: 0.25, m: 0.7, env: 1.6 }), 13, 2.4); k.box(196, 152, 88, 34, 3, mat('#b0222a', { r: 0.18, m: 0.6, env: 1.8 }), 17, 2); k.box(222, 155, 40, 28, 5.4, mat('#0c1820', { r: 0.05, m: 0.9, env: 2 }), 19.4, 2.6);
    k.box(189.6, 152, 0.6, 7, 1.6, glow(C.magenta, 2.4), 15, 0); k.box(189.6, 179, 0.6, 7, 1.6, glow(C.magenta, 2.4), 15, 0); k.box(289.8, 152, 0.6, 7, 1.6, glow(C.bone, 2.6), 15, 0); k.box(289.8, 179, 0.6, 7, 1.6, glow(C.bone, 2.6), 15, 0);
    [[204, 146], [268, 146], [204, 188], [268, 188]].forEach(([x, y]) => { k.box(x, y, 14, 4, 4, DARK, 12, 1.4); k.box(x + 1, y + 0.5, 12, 3, 0.5, glow(C.cyan, 2.4), 11.6, 0); }); k.accent(240, 169, C.cyan, 1, 8, 90);
    // Workbenches and red tool chests.
    k.table(36, 46, 100, 18, wood('#5a4a36'), 11); k.monitor(52, 56, C.cyan, 10, 'S', 'line'); k.box(70, 50, 16, 7, 3, mat(C.rust, { r: 0.4 }), 11, 0.5); k.cyl(100, 54, 3, 5, CHROME, 11); k.box(112, 49, 18, 3, 1, CHROME, 11, 0.3);
    k.table(344, 46, 100, 18, wood('#5a4a36'), 11); k.box(354, 50, 12, 8, 4, CHROME, 11, 0.5); k.box(374, 49, 20, 9, 5, mat(C.cyan, { r: 0.3 }), 11, 0.8); k.cyl(414, 55, 3.4, 3, mat(C.rust, { r: 0.4 }), 11);
    [196, 220, 244, 268].forEach((x) => { k.box(x, 36, 21, 14, 18, mat('#b0222a', { r: 0.25, m: 0.5 }), 1, 0.5); for (let h = 4; h < 18; h += 4.4) k.box(x + 2, 49.8, 17, 0.5, 0.6, CHROME, h, 0); [[x + 2, 38], [x + 17, 38], [x + 2, 46], [x + 17, 46]].forEach(([wx, wy]) => k.cyl(wx + 1, wy + 1, 1, 1, DARK)); });
    // Parts crates, tyres, drums.
    [[36, 138, C.rust], [56, 148, '#2e4a5a'], [36, 166, '#7a3a30']].forEach(([x, y, c]) => k.crate(x, y, 18, c)); k.crate(44, 144, 14, C.amber, 14.4);
    [[412, 132], [426, 150], [408, 164]].forEach(([x, y], i) => { for (let s = 0; s <= i % 2; s += 1) { const o = k.mesh(new THREE.TorusGeometry(7, 3.4, 14, 32), mat('#121216', { r: 0.9 })); const [tx, tz] = k.T(x, y); o.position.set(tx, 3.4 + s * 6.8, tz); o.rotation.x = Math.PI / 2; } });
    [[300, 250, C.rust], [316, 260, '#2e4a5a'], [330, 248, C.amber]].forEach(([x, y, c]) => { k.cyl(x, y, 6, 15, mat(c, { r: 0.35, m: 0.5 })); k.cyl(x, y, 6.2, 0.8, CHROME, 5); k.cyl(x, y, 6.2, 0.8, CHROME, 10); });
    // Robot charging bays.
    [196, 236].forEach((y) => { k.box(420, y, 30, 30, 1, mat('#1d2a33', { r: 0.4 }), 0, 0.3); k.ring(435, y + 15, 11, C.cyan, 2.2, 0.5).position.y = 1.3; k.cyl(435, y + 15, 3, 0.6, glow(C.cyan, 2), 1); k.box(446, y + 2, 4, 6, 20, DARK, 0, 0.5); k.box(445.6, y + 3, 0.5, 4, 12, glow(C.amber, 1.8), 5, 0); k.accent(435, y + 15, C.cyan, 0.3, 14, 60); });
    // Overhead crane hook hanging low, service desk, waiting sofa.
    k.box(30, 98, 420, 3, 2.4, mat(C.amber, { r: 0.4, m: 0.5 }), 40, 0); k.box(232, 94, 16, 11, 6, mat(C.amber, { r: 0.4, m: 0.5 }), 34, 0.6); k.cyl(240, 99.5, 0.4, 8, CHROME, 26);
    k.ownerDesk(110, 264, { rug: '#3a352d', screens: [C.amber, C.cyan], w: 50, light: C.amber, kind: 'line' });
    k.sofa(232, 282, 76, '#3a352d', 'S'); k.lamp(186, 270); k.credenza('L', 196, 44, wood('#3a352d'), [C.steel, C.amber, C.rust]); k.credenza('R', 62, 56, wood('#3a352d'), [C.steel, C.cyan, C.rust]);
    corners(k, [[452, 292], [30, 300], [372, 292]]); k.accent(240, 60, C.amber, 0.6, 40, 200);
  } },

  // Trading Tower.
  trading: { floor: ['marble', '#14231f', '#8fe07a'], wall: '#12303a', neon: C.green, build: (k) => {
    for (let i = 0; i < 4; i += 1) { k.wscreen(26 + i * 46, 42, i % 2 ? C.magenta : C.green, i % 2 ? 'line' : 'bars'); k.wscreen(272 + i * 46, 42, i % 2 ? C.green : C.cyan, i % 2 ? 'bars' : 'line'); }
    k.ownerDesk(240, 76, { rug: '#14332e', screens: [C.green, C.cyan, C.green, C.magenta, C.green], w: 84, light: C.green });
    k.chair(214, 122, '#1f4a44', 'N'); k.chair(266, 122, '#1f4a44', 'N');
    // Analyst pods.
    [[64, 150], [64, 214], [360, 150], [360, 214]].forEach(([x, y]) => { k.desk(x + 28, y + 6, 56, 13, { top: stone('#10201c') }); k.monitor(x + 14, y + 4, C.green, 10, 'S', 'bars'); k.monitor(x + 28, y + 4, C.cyan, 10, 'S', 'line'); k.monitor(x + 42, y + 4, C.green, 10, 'S', 'text'); k.chair(x + 28, y + 22, '#1f4a44', 'N'); });
    // The ticker ring: a round table inside a ring of light.
    k.round(240, 192, 18, stone('#10201c'), 10); k.ring(240, 192, 44, C.green, 2.4, 0.6); k.ring(240, 192, 48, C.magenta, 1, 0.3);
    for (let a = 0; a < 24; a += 1) { const t = (a * Math.PI) / 12; k.box(240 + Math.cos(t) * 38 - 1.5, 192 + Math.sin(t) * 38 - 1, 3, 2, 0.4, glow(a % 3 ? C.green : C.magenta, 2), 0.1, 0).castShadow = false; }
    { const [tx, tz] = k.T(240, 192); for (let i = 0; i < 9; i += 1) { const h = 3 + rnd() * 12; const o = k.mesh(new THREE.BoxGeometry(2, h, 2), glow(i % 3 ? C.green : C.magenta, 1.8)); o.position.set(tx - 12 + i * 3, 10 + h / 2, tz); o.castShadow = false; } }
    [[214, 192, 'E'], [266, 192, 'W'], [240, 166, 'S'], [240, 218, 'N']].forEach(([x, y, f]) => k.chair(x, y, '#1f4a44', f)); k.accent(240, 192, C.green, 0.9, 36, 150);
    k.fscreen(160, 66, 28, C.green, 'bars'); k.fscreen(320, 66, 28, C.magenta, 'line');
    k.rug(180, 240, 120, 54, '#14332e', C.green); k.sofa(240, 258, 92, '#1f4a44', 'S'); k.round(240, 284, 8, stone('#cdc7ba'), 7);
    k.credenza('L', 56, 76, wood('#162a2a'), [C.gold, C.green, C.cyan]); k.credenza('R', 56, 76, wood('#162a2a'), [C.gold, C.green, C.magenta]);
    k.pedestal(150, 276, C.gold, 'knot'); k.pedestal(330, 276, C.gold, 'gem'); k.lamp(180, 252, C.green); k.lamp(300, 252, C.green); corners(k);
  } },

  // The Home: family.
  family: { floor: ['wood', '#6a4a34', null], wall: '#6b4638', neon: C.amber, build: (k) => {
    // Kitchen along the back wall with an island.
    k.box(24, 14, 156, 14, 11, mat('#f2ede2', { r: 0.4 }), 0, 0.3); k.box(23, 14, 158, 15, 1, stone('#cdc7ba'), 11, 0.2); k.box(38, 17, 20, 9, 0.4, DARK, 12, 0); [43, 53].forEach((x) => k.cyl(x, 21.5, 2.4, 0.3, mat('#55555c', { r: 0.3, m: 0.8 }), 12.4)); k.box(96, 17, 24, 9, 0.3, CHROME, 12, 0); k.cyl(108, 16, 0.5, 5, CHROME, 12); k.box(150, 14, 22, 14, 30, mat('#c9ccd4', { r: 0.2, m: 0.9 }), 0, 0.5);
    k.box(60, 50, 90, 16, 11, mat('#f2ede2', { r: 0.4 }), 0, 0.3); k.box(58, 48, 94, 20, 1.2, stone('#cdc7ba'), 11, 0.3); [74, 96, 118, 138].forEach((x) => k.stool(x, 76, '#c9a37a')); k.cyl(84, 57, 3.6, 2, mat('#8a6244', { r: 0.6 }), 12.2, 2.4); [[82, 56, C.red], [85, 58, C.amber], [86, 55, C.green]].forEach(([x, y, c]) => k.sph(x, y, 1.3, mat(c, { r: 0.4 }), 15));
    // Fireplace.
    k.box(296, 14, 68, 10, 36, mat('#8a4a3a', { r: 0.9 }), 0, 0.4); k.box(310, 22, 40, 2.6, 16, DARK, 0, 0); k.box(316, 23, 28, 2, 8, glow('#ff7a2a', 2.6), 1, 0.8); k.box(292, 14, 76, 12, 1.6, wood('#3b2a22'), 20, 0.3); k.accent(330, 40, '#ff8a3a', 0.9, 14, 130);
    // Living room.
    k.rug(262, 56, 146, 96, '#873E35', C.amber); k.sofa(334, 124, 96, '#d9c2a0', 'N'); k.armchair(280, 92, '#d9c2a0', 'E'); k.armchair(390, 92, '#d9c2a0', 'W'); k.round(334, 92, 12, wood('#3b2a22'), 7);
    // Dining table for eight.
    k.rug(40, 104, 140, 72, '#5a3a2c', C.amber); k.table(60, 126, 100, 28, wood('#5a3d2c'), 10.5); for (let i = 0; i < 3; i += 1) { k.chair(76 + i * 34, 116, '#873E35', 'S'); k.chair(76 + i * 34, 164, '#873E35', 'N'); k.cyl(76 + i * 34, 140, 3.4, 0.5, mat(C.bone, { r: 0.3 }), 10.5); } k.chair(50, 140, '#873E35', 'E'); k.chair(170, 140, '#873E35', 'W'); k.cyl(110, 140, 2, 6, mat('#2e4a5a', { r: 0.2 }), 10.5, 1.2); k.accent(110, 140, C.amber, 0.7, 40, 130);
    // Piano and a play corner.
    k.box(380, 202, 62, 24, 12, mat('#101014', { r: 0.08, env: 2 }), 2, 0.8); k.box(384, 224, 54, 6, 1, mat(C.bone, { r: 0.2 }), 10, 0.1); for (let x = 386; x < 436; x += 4) k.box(x, 224, 2, 3.6, 0.5, DARK, 11, 0); k.box(392, 234, 38, 9, 6, leather('#3b2a22'), 0, 1);
    k.rug(44, 200, 92, 70, '#2f5a44', C.amber); [[58, 214, C.magenta], [82, 232, C.cyan], [104, 214, C.amber], [68, 246, C.purple]].forEach(([x, y, c]) => k.box(x, y, 9, 9, 9, mat(c, { r: 0.5 }), 0.5, 1)); k.sph(96, 248, 5, mat(C.red, { r: 0.4 }), 5.5); k.box(112, 236, 16, 22, 12, mat('#f2ede2', { r: 0.6 }), 0.5, 1.5);
    // The family planner's desk.
    k.ownerDesk(240, 226, { rug: '#5a3a2c', screens: [C.amber, C.cyan], w: 50, light: C.amber, top: wood('#3b2a22'), base: wood('#2a1e18'), kind: 'grid' });
    // Bookshelf, photo table, pet bed, coat bench.
    k.bookcase(196, 78, [C.rust, C.bone, '#2f5a44', C.amber, C.cyan], wood('#5a3d2c'));
    k.cyl(318, 280, 10, 3, mat('#873E35', { r: 0.95 }), 0); k.cyl(318, 280, 7, 1, mat('#d9c2a0', { r: 0.95 }), 3);
    k.box(126, 290, 60, 12, 6, leather('#c9a37a'), 0, 1.4); k.credenza('R', 150, 44, wood('#5a3d2c'), [C.rust, C.bone, C.amber]); k.credenza('L', 204, 40, wood('#5a3d2c'), [C.bone, C.amber]);
    k.lamp(416, 122, C.amber); k.lamp(256, 122, C.amber); corners(k, [[452, 40], [30, 292], [452, 292], [206, 292]]);
  } },

  // Signal Station: outreach.
  outreach: { floor: ['tile', '#261d30', '#30253c'], wall: '#241c2e', neon: C.magenta, build: (k) => {
    k.wscreen(150, 180, C.magenta, 'map'); k.wscreen(46, 90, C.amber, 'line'); k.wscreen(346, 90, C.purple, 'text');
    k.ownerDesk(240, 62, { rug: '#3a2548', screens: [C.magenta, C.amber, C.magenta], w: 60, light: C.magenta, kind: 'text' });
    // Signal rings rippling across the floor from the owner's desk.
    [84, 100, 116].forEach((r, i) => { const o = k.mesh(new THREE.TorusGeometry(r, 0.4, 6, 120, Math.PI * 0.8), glow(C.magenta, 1.6 - i * 0.3)); const [tx, tz] = k.T(240, 62); o.position.set(tx, 0.2, tz); o.rotation.set(Math.PI / 2, 0, Math.PI * 0.1); o.castShadow = false; });
    // Glass call pods.
    [[26, 40], [26, 112], [26, 184]].forEach(([x, y]) => { k.box(x, y, 52, 50, 0.6, mat('#2c2333', { r: 0.9 }), 0, 0); [[x, y, 52, 1], [x, y + 49, 52, 1], [x + 51, y, 1, 14], [x + 51, y + 36, 1, 14]].forEach(([wx, wy, w, d]) => { const o = k.box(wx, wy, w, d, 30, mat('#ffb0e0', { r: 0.05, a: 0.18, env: 2 }), 0, 0); o.castShadow = false; k.box(wx, wy, w, d, 0.5, glow(C.magenta, 1.6), 30, 0); });
      k.desk(x + 22, y + 14, 34, 11, { top: stone('#1d1b20') }); k.monitor(x + 15, y + 12, C.magenta, 10, 'S', 'text'); k.monitor(x + 29, y + 12, C.amber, 10, 'S', 'line'); k.chair(x + 22, y + 30, '#5a2f6a', 'N'); k.accent(x + 24, y + 24, C.magenta, 0.25, 20, 60); });
    // Mail-out table with parcels and paper planes.
    k.table(354, 60, 96, 26, stone('#2c2333'), 10); [[362, 66], [384, 72], [408, 64], [428, 72]].forEach(([x, y], i) => { const o = k.mesh(new THREE.ConeGeometry(3, 9, 3), mat(C.bone, { r: 0.8 })); const [tx, tz] = k.T(x + 4, y + 3); o.position.set(tx, 11, tz); o.rotation.set(Math.PI / 2, 0, 0.6 + i); o.scale.z = 0.3; });
    [[366, 100], [396, 100], [426, 100]].forEach(([x, y], i) => { k.crate(x, y, 15, C.bone); k.box(x - 0.1, y + 6.5, 15.2, 2, 12.1, mat([C.magenta, C.amber, C.purple][i], { r: 0.5 }), 0, 0); });
    // Satellite dish model.
    k.pedestal(340, 150, C.bone, 'orb'); { const [tx, tz] = k.T(340, 150); const d = k.mesh(new THREE.SphereGeometry(8, 32, 12, 0, 6.3, 0, 1.0), mat('#e8e3d8', { r: 0.3, m: 0.4 })); d.position.set(tx, 30, tz); d.rotation.set(Math.PI - 0.7, 0, 0.3); d.material.side = THREE.DoubleSide; }
    // Welcome lounge by the door.
    k.rug(140, 164, 200, 110, '#3a2548', C.magenta); k.sofa(190, 184, 70, '#8a2f6a', 'S'); k.sofa(290, 184, 70, '#8a2f6a', 'S'); k.round(240, 226, 14, stone('#cdc7ba'), 7); k.armchair(196, 250, '#8a2f6a', 'N'); k.armchair(284, 250, '#8a2f6a', 'N'); k.accent(240, 222, C.magenta, 0.6, 40, 160);
    // Thank-you gift table.
    k.table(366, 262, 70, 16, stone('#2c2333'), 10); [372, 388, 404, 420].forEach((x, i) => { const c = [C.magenta, C.amber, C.cyan, C.bone][i]; k.box(x, 265, 10, 10, 7, mat(c, { r: 0.5 }), 10, 0.5); k.box(x + 4, 264.9, 2, 10.2, 7.1, GOLD, 10, 0); });
    k.credenza('R', 130, 64, undefined, [C.magenta, C.amber, C.bone, C.purple]); k.lamp(128, 176, C.magenta); k.lamp(352, 176, C.magenta); k.lamp(400, 200, C.amber); k.lamp(430, 232, C.amber);
    corners(k, [[452, 40], [30, 296], [452, 296], [110, 296]]);
  } },
};
