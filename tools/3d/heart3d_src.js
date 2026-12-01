/* 冠動脈の 3D 模型（2026-12-01 試作）
   目的：AHA 分類の 1〜15 の場所を、心臓を回しながら立体で確かめられるようにする。
   作り：three.js で心臓を単純な形で組み立てる（実物の CT から作った形ではない。位置関係を覚えるための模型）。
   ビルド：tools/3d/build.sh → vendor/heart3d.js（アプリは図を開いて「3D で見る」を押したときだけ読む）
   番号の説明文は、アプリの本文（「AHA 分類：番号と場所」の節）を受け取って出す。ここには書かない（本文と食い違わないように） */
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { CSS2DRenderer, CSS2DObject } from 'three/examples/jsm/renderers/CSS2DRenderer.js';

const D = Math.PI / 180;
const COL = { rca: 0xC62828, lmt: 0x263238, lad: 0x00838F, lcx: 0x2E7D32 };
const CSS = { rca: '#C62828', lmt: '#263238', lad: '#00838F', lcx: '#2E7D32' };

/* 心室の表面：θ（0＝左、90＝前、180＝右、270＝後ろ）、t（0＝心基部、1＝心尖） */
function S(th, t, k = 1) {
  const y = 0.35 - 1.75 * t;
  const r = Math.pow(Math.max(0, 1 - Math.pow(t, 2.4)), 0.55);
  return new THREE.Vector3(r * Math.cos(th * D) * k, y, 0.82 * r * Math.sin(th * D) * k);
}
const ON = 1.035; // 血管は表面から少し浮かせる
/* 表面に沿う道：[θ,t] の点を細かくつないで曲線にする */
function surf(pairs, n = 40) {
  const pts = [];
  for (let i = 0; i < pairs.length - 1; i++) {
    const [a1, b1] = pairs[i], [a2, b2] = pairs[i + 1];
    for (let j = 0; j < n; j++) { const f = j / n; pts.push(S(a1 + (a2 - a1) * f, b1 + (b2 - b1) * f, ON)); }
  }
  const [a, b] = pairs[pairs.length - 1]; pts.push(S(a, b, ON));
  return pts;
}
function tube(points, radius, color, opts = {}) {
  const curve = new THREE.CatmullRomCurve3(points);
  const g = new THREE.TubeGeometry(curve, Math.max(24, points.length * 2), radius, 10, false);
  const m = new THREE.MeshStandardMaterial({ color, roughness: 0.45, metalness: 0.05, transparent: !!opts.ghost, opacity: opts.ghost ? 0.25 : 1 });
  const mesh = new THREE.Mesh(g, m); mesh.userData.curve = curve; return mesh;
}
function blob(c, s, color, rough = 0.7) {
  const g = new THREE.SphereGeometry(1, 40, 28);
  const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color, roughness: rough }));
  m.position.set(...c); m.scale.set(...s); return m;
}

export function mount(el, segText = {}) {
  el.innerHTML = '';
  el.style.position = 'relative';
  const W = () => el.clientWidth || 340, H = () => el.clientHeight || 340;
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setSize(W(), H());
  renderer.domElement.style.touchAction = 'none';
  el.appendChild(renderer.domElement);
  const lr = new CSS2DRenderer();
  lr.setSize(W(), H());
  Object.assign(lr.domElement.style, { position: 'absolute', top: '0', left: '0', pointerEvents: 'none' });
  el.appendChild(lr.domElement);

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(32, W() / H(), 0.1, 100);
  camera.position.set(0, 0.2, 8.2);
  scene.add(camera);
  scene.add(new THREE.HemisphereLight(0xffffff, 0x775555, 1.1));
  const key = new THREE.DirectionalLight(0xffffff, 1.6); key.position.set(2, 3, 4); camera.add(key);

  const heart = new THREE.Group();
  heart.rotation.set(-22 * D, 0, 40 * D, 'XYZ'); // 心尖を左前下へ
  scene.add(heart);

  /* 心室 */
  {
    const NT = 72, NS = 48, pos = [], idx = [];
    for (let i = 0; i <= NS; i++) for (let j = 0; j <= NT; j++) { const p = S(j / NT * 360, i / NS); pos.push(p.x, p.y, p.z); }
    for (let i = 0; i < NS; i++) for (let j = 0; j < NT; j++) {
      const a = i * (NT + 1) + j, b = a + NT + 1; idx.push(a, b, a + 1, b, b + 1, a + 1);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
    heart.add(new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: 0xC9705F, roughness: 0.75, side: THREE.DoubleSide })));
    // 心室中隔の溝（前・後ろ）を少し暗い線で
    heart.add(tube(surf([[75, 0.05], [75, 0.97]]).map(p => p.multiplyScalar(0.995)), 0.012, 0x9E4B3E));
  }
  /* 心房と大血管（位置関係の目安） */
  heart.add(blob([-0.74, 0.48, 0.02], [0.5, 0.5, 0.56], 0xB55E52));          // 右房
  heart.add(blob([-0.55, 0.78, 0.42], [0.22, 0.16, 0.18], 0xB55E52));        // 右心耳
  heart.add(blob([0.25, 0.52, -0.58], [0.62, 0.4, 0.45], 0xB86456));         // 左房
  heart.add(blob([0.78, 0.55, 0.22], [0.25, 0.14, 0.2], 0xB86456));          // 左心耳
  const vessel = (pts, r, color) => { const c = new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(...p)));
    return new THREE.Mesh(new THREE.TubeGeometry(c, 60, r, 18, false), new THREE.MeshStandardMaterial({ color, roughness: 0.55 })); };
  heart.add(vessel([[0, 0.3, 0.05], [0, 1.0, 0.1], [0.1, 1.55, 0], [0.35, 1.8, -0.35], [0.55, 1.6, -0.72], [0.6, 0.8, -0.86]], 0.24, 0xD9776A)); // 大動脈
  heart.add(vessel([[0.32, 0.3, 0.42], [0.42, 0.95, 0.46], [0.5, 1.25, 0.15]], 0.22, 0x7E9BD6));  // 肺動脈幹
  heart.add(vessel([[0.5, 1.25, 0.15], [0.75, 1.32, -0.05], [1.0, 1.3, -0.25]], 0.13, 0x7E9BD6));
  heart.add(vessel([[0.5, 1.25, 0.15], [0.1, 1.22, -0.25], [-0.6, 1.15, -0.25]], 0.13, 0x7E9BD6));
  heart.add(vessel([[-0.62, 0.7, -0.08], [-0.64, 1.75, -0.12]], 0.17, 0x7E9BD6)); // 上大静脈
  heart.add(vessel([[-0.58, 0.1, -0.35], [-0.6, -0.65, -0.48]], 0.18, 0x7E9BD6)); // 下大静脈

  /* 冠動脈：番号ごとに道を決める */
  const AV = 0.04;
  const segs = []; // {id, sys, mesh, label}
  const add = (id, sys, pts, r, opt = {}) => { const m = tube(pts, r, COL[sys], opt); heart.add(m); segs.push({ id, sys, mesh: m, opt }); return m; };
  const A0 = new THREE.Vector3(-0.12, 0.6, 0.3), A1 = new THREE.Vector3(0.14, 0.6, 0.08);
  // RCA（右冠動脈）
  const rcaStart = [A0, new THREE.Vector3(-0.35, 0.55, 0.55), ...surf([[130, AV], [165, AV]])];
  add('1', 'rca', rcaStart, 0.05);
  add('2', 'rca', surf([[165, AV], [195, AV]]), 0.05);
  const rca3R = add('3', 'rca', surf([[195, AV], [250, AV]]), 0.045, { dom: 'R' });
  const rca3L = add('3', 'rca', surf([[195, AV], [215, AV]]), 0.045, { dom: 'L' });
  add('4PD', 'rca', surf([[250, AV], [252, 0.35], [255, 0.75]]), 0.034, { dom: 'R' });
  add('4AV', 'rca', surf([[250, AV], [292, AV]]), 0.03, { dom: 'R' });
  add('AM', 'rca', surf([[195, AV], [198, 0.3], [200, 0.6]]), 0.022, { minor: true });
  // LMT（左主幹部）
  const B = S(60, 0.02, ON);
  add('5', 'lmt', [A1, new THREE.Vector3(0.3, 0.52, 0.18), B], 0.065);
  // LAD（左前下行枝）
  add('6', 'lad', [B, ...surf([[70, 0.06], [75, 0.22]])], 0.05);
  add('7', 'lad', surf([[75, 0.22], [75, 0.5]]), 0.045);
  add('8', 'lad', surf([[75, 0.5], [78, 0.8], [90, 0.97], [230, 0.97], [250, 0.9]]), 0.038);
  add('9', 'lad', surf([[75, 0.18], [55, 0.35], [40, 0.55]]), 0.03);
  add('10', 'lad', surf([[75, 0.45], [58, 0.62], [45, 0.8]]), 0.026);
  // LCX（左回旋枝）
  add('11', 'lcx', [B, ...surf([[50, AV], [25, AV]])], 0.05);
  add('12', 'lcx', surf([[25, AV], [20, 0.35], [15, 0.7]]), 0.032);
  add('13', 'lcx', surf([[25, AV], [-40, AV]]), 0.042, { dom: 'R' });
  add('13', 'lcx', surf([[25, AV], [-110, AV]]), 0.042, { dom: 'L' });
  add('14', 'lcx', surf([[-40, AV], [-55, 0.3], [-60, 0.55]]), 0.03);
  add('15', 'lcx', surf([[-110, AV], [-107, 0.35], [-105, 0.75]]), 0.034, { dom: 'L' });

  /* 番号の札 */
  const info = document.createElement('div');
  Object.assign(info.style, { position: 'absolute', left: '6px', right: '6px', top: '44px', background: 'rgba(255,255,255,.94)', color: '#1F2A44', border: '1px solid #cfd8dc', borderRadius: '10px', padding: '6px 8px', fontSize: '12.5px', lineHeight: '1.5', display: 'none', zIndex: '3' });
  el.appendChild(info);
  const showInfo = (id, sys) => {
    const t = segText[id] || '';
    info.innerHTML = `<b style="color:${CSS[sys]}">#${id}</b> ${t ? t.replace(/</g, '&lt;') : ''}`;
    info.style.top = ((bar ? bar.offsetHeight : 34) + 12) + 'px';
    info.style.display = '';
  };
  const labels = [];
  const mkLabel = (text, color, small) => {
    const d = document.createElement('div');
    d.textContent = text;
    Object.assign(d.style, small
      ? { font: '600 10px sans-serif', color: '#455A64', background: 'rgba(255,255,255,.75)', padding: '1px 4px', borderRadius: '6px', pointerEvents: 'none', whiteSpace: 'nowrap' }
      : { font: '700 11px sans-serif', color, background: '#fff', border: `2px solid ${color}`, borderRadius: '999px', minWidth: '20px', height: '20px', lineHeight: '16px', textAlign: 'center', padding: '0 3px', pointerEvents: 'auto', cursor: 'pointer', boxSizing: 'border-box' });
    return d;
  };
  segs.forEach(s => {
    if (s.opt.minor) return;
    const p = s.mesh.userData.curve.getPoint(0.55).clone().multiplyScalar(1.07);
    const d = mkLabel(s.id, CSS[s.sys]);
    d.addEventListener('click', e => { e.stopPropagation(); showInfo(s.id, s.sys); });
    d.addEventListener('pointerdown', e => e.stopPropagation());
    const o = new CSS2DObject(d); o.position.copy(p); heart.add(o);
    labels.push({ o, d, seg: s });
  });
  const place = [['大動脈', [0.05, 1.95, 0]], ['肺動脈', [0.6, 1.0, 0.75]], ['右房', [-1.25, 0.5, 0.2]], ['左房', [0.6, 0.6, -1.0]], ['心尖部', [0.05, -1.8, 0]]];
  place.forEach(([t, p]) => { const o = new CSS2DObject(mkLabel(t, '', true)); o.position.set(...p); heart.add(o); labels.push({ o, d: o.element, small: true }); });

  /* 優位性（右優位・左優位）の切り替え */
  let dom = 'R';
  const applyDom = () => {
    segs.forEach(s => { const v = !s.opt.dom || s.opt.dom === dom; s.mesh.visible = v; });
    labels.forEach(l => { if (l.seg) l.o.visible = l.seg.mesh.visible; });
  };
  applyDom();

  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enablePan = false; controls.enableDamping = true; controls.dampingFactor = 0.12;
  controls.minDistance = 4.5; controls.maxDistance = 12; controls.target.set(0, 0.1, 0);
  controls.update();
  renderer.domElement.addEventListener('pointerdown', () => { info.style.display = 'none'; });

  /* ボタン：向きと優位性 */
  const bar = document.createElement('div');
  Object.assign(bar.style, { position: 'absolute', top: '6px', left: '6px', right: '6px', display: 'flex', flexWrap: 'wrap', gap: '4px', zIndex: '3' });
  const btn = (t, f) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = t; b.className = 'small';
    Object.assign(b.style, { fontSize: '11px', padding: '3px 8px' }); b.onclick = e => { e.stopPropagation(); f(b); }; bar.appendChild(b); return b; };
  const view = (az, el2) => { const r = camera.position.distanceTo(controls.target);
    const v = new THREE.Vector3(r * Math.sin(az * D) * Math.cos(el2 * D), r * Math.sin(el2 * D), r * Math.cos(az * D) * Math.cos(el2 * D));
    camera.position.copy(controls.target).add(v); controls.update(); };
  btn('前', () => view(0, 2)); btn('左（側壁）', () => view(80, 5)); btn('下（下壁）', () => view(-20, -70)); btn('後ろ', () => view(180, 5));
  btn('左優位にする', b => { dom = dom === 'R' ? 'L' : 'R'; b.textContent = dom === 'R' ? '左優位にする' : '右優位に戻す'; applyDom(); });
  el.appendChild(bar);

  /* 裏側の札は薄くする */
  const center = new THREE.Vector3(0, -0.3, 0), wp = new THREE.Vector3(), wc = new THREE.Vector3(), cd = new THREE.Vector3();
  const fade = () => {
    heart.localToWorld(wc.copy(center));
    cd.copy(camera.position).sub(wc).normalize();
    labels.forEach(l => { l.o.getWorldPosition(wp); const dot = wp.sub(wc).normalize().dot(cd);
      l.d.style.opacity = dot < -0.1 ? (l.small ? '0' : '0.18') : '1'; });
  };
  const ro = new ResizeObserver(() => { camera.aspect = W() / H(); camera.updateProjectionMatrix(); renderer.setSize(W(), H()); lr.setSize(W(), H()); });
  ro.observe(el);
  let alive = true;
  const loop = () => {
    if (!alive) return;
    if (!el.isConnected) { alive = false; ro.disconnect(); renderer.dispose(); return; }
    controls.update(); fade(); renderer.render(scene, camera); lr.render(scene, camera);
    requestAnimationFrame(loop);
  };
  loop();
  return { dispose() { alive = false; ro.disconnect(); renderer.dispose(); el.innerHTML = ''; } };
}
