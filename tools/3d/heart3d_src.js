/* 冠動脈の 3D 模型（2026-12-01 試作・実物の形の版）
   目的：AHA 分類の 1〜15 の場所を、実物に近い心臓を回しながら立体で確かめられるようにする。
   形のデータ：BodyParts3D, © The Database Center for Life Science licensed under CC Attribution 4.0 International
     （人の CT・MRI から作られた形。細かさを減らし、冠動脈を AHA の区域ごとに分けて使っている。作り方は tools/3d/README.txt）
   ビルド：tools/3d/build.sh → vendor/heart3d.js と vendor/heart3d.glb（アプリは「3D で見る」を押したときだけ読む）
   番号の説明文は、アプリの本文（「AHA 分類：番号と場所」の節）を受け取って出す。ここには書かない（本文と食い違わないように） */
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { CSS2DRenderer, CSS2DObject } from 'three/examples/jsm/renderers/CSS2DRenderer.js';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import LABELS from './labels.json';

const D = Math.PI / 180;
/* 区域 → 系統（札の色と、色分けのときの血管の色） */
const SYS = { '1': 'rca', '2': 'rca', '3': 'rca', '4PD': 'rca', '4AV': 'rca', rca_minor: 'rca',
  '5': 'lmt', '6': 'lad', '7': 'lad', '8': 'lad', '9': 'lad', '10': 'lad', lad_minor: 'lad',
  '11': 'lcx', '12': 'lcx', '13': 'lcx', '14': 'lcx' };
const CSS = { rca: '#C62828', lmt: '#263238', lad: '#00838F', lcx: '#2E7D32' };
const CODE = { rca: 0xD32F2F, lmt: 0x37474F, lad: 0x00897B, lcx: 0x43A047 };
/* 実物に近い色：心筋は暗い赤、血管は少し明るく、大血管は白っぽい */
const REAL = { muscle: 0x6E2420, atrium: 0x7A2E28, artery: 0xA8483A, aorta: 0xCFA294, pa: 0xC49388, vc: 0x5A3A4C, pv: 0x86443C, vein: 0x4A3656 };
const ORDER = ['1', '2', '3', '4PD', '4AV', '5', '6', '7', '8', '9', '10', '11', '12', '13', '14'];

export function mount(el, segText = {}) {
  el.innerHTML = '';
  el.style.position = 'relative';
  const W = () => el.clientWidth || 340, H = () => el.clientHeight || 340;
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setSize(W(), H());
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.95;
  renderer.domElement.style.touchAction = 'none';
  el.appendChild(renderer.domElement);
  const lr = new CSS2DRenderer();
  lr.setSize(W(), H());
  Object.assign(lr.domElement.style, { position: 'absolute', top: '0', left: '0', pointerEvents: 'none' });
  el.appendChild(lr.domElement);

  const scene = new THREE.Scene();
  const pm = new THREE.PMREMGenerator(renderer);
  scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.55;
  const camera = new THREE.PerspectiveCamera(30, W() / H(), 0.1, 100);
  camera.position.set(0, 0.15, 11);
  scene.add(camera);
  const key = new THREE.DirectionalLight(0xffffff, 1.4); key.position.set(2, 3, 4); camera.add(key);
  scene.add(new THREE.HemisphereLight(0xffffff, 0x553333, 0.5));

  const msg = document.createElement('div');
  msg.textContent = '模型を読み込み中…';
  Object.assign(msg.style, { position: 'absolute', inset: '0', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '13px', color: '#607D8B' });
  el.appendChild(msg);

  /* 番号を押したときの説明 */
  const info = document.createElement('div');
  Object.assign(info.style, { position: 'absolute', left: '6px', right: '6px', top: '44px', background: 'rgba(255,255,255,.94)', color: '#1F2A44', border: '1px solid #cfd8dc', borderRadius: '10px', padding: '6px 8px', fontSize: '12.5px', lineHeight: '1.5', display: 'none', zIndex: '3' });
  el.appendChild(info);

  const heart = new THREE.Group(); scene.add(heart);
  const segMesh = {}, mats = [];
  let coded = false, picked = null, seeThru = false;
  const cover = []; // 心房・大血管の材質（「根元を見る」で透かす）
  const paint = () => {
    Object.entries(segMesh).forEach(([id, m]) => {
      const sys = SYS[id];
      m.material.color.setHex(coded ? CODE[sys] : REAL.artery);
      const on = picked && (id === picked || (picked === '15' && id === '4PD'));
      m.material.emissive.setHex(on ? 0xFFC107 : 0x000000);
      m.material.emissiveIntensity = on ? 0.9 : 0;
    });
  };
  const esc = t => (t || '').replace(/</g, '&lt;');
  const showInfo = id => {
    const t = segText[id] || '';
    info.innerHTML = id === '15'
      ? `<b style="color:${CSS.lcx}">#15</b> ${esc(t)}<br>この模型は右優位の心臓なので #15 はない。右優位では、同じ場所（下壁の後室間溝）を右冠動脈の <b style="color:${CSS.rca}">#4PD</b> が走る（光っている血管）。`
      : `<b style="color:${CSS[SYS[id]]}">#${id}</b> ${esc(t)}`;
    info.style.top = (bar.offsetHeight + 12) + 'px';
    info.style.display = '';
    picked = id; dirty = true; paint();
  };

  const labels = [];
  const mkLabel = (text, color) => {
    const d = document.createElement('div');
    d.textContent = text;
    Object.assign(d.style, { font: '700 11px sans-serif', color, background: '#fff', border: `2px solid ${color}`, borderRadius: '999px', minWidth: '20px', height: '20px', lineHeight: '16px', textAlign: 'center', padding: '0 3px', pointerEvents: 'auto', cursor: 'pointer', boxSizing: 'border-box' });
    return d;
  };

  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enablePan = false; controls.enableDamping = true; controls.dampingFactor = 0.12;
  controls.minDistance = 5; controls.maxDistance = 16; controls.target.set(0, 0.15, 0);
  controls.update();
  renderer.domElement.addEventListener('pointerdown', () => { info.style.display = 'none'; picked = null; paint(); });

  /* ボタン：向き・色・静脈 */
  const bar = document.createElement('div');
  Object.assign(bar.style, { position: 'absolute', top: '6px', left: '6px', right: '6px', display: 'flex', flexWrap: 'wrap', gap: '4px', zIndex: '3' });
  const btn = (t, f) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = t; b.className = 'small';
    Object.assign(b.style, { fontSize: '11px', padding: '3px 8px' }); b.onclick = e => { e.stopPropagation(); f(b); }; bar.appendChild(b); return b; };
  const HOME = new THREE.Vector3(0, 0.15, 0);
  const view = (az, e2, dist, tgt) => { if (tgt) controls.target.copy(tgt); const r = dist || camera.position.distanceTo(controls.target);
    const v = new THREE.Vector3(r * Math.sin(az * D) * Math.cos(e2 * D), r * Math.sin(e2 * D), r * Math.cos(az * D) * Math.cos(e2 * D));
    camera.position.copy(controls.target).add(v); controls.update(); };
  btn('前', () => view(0, 0, null, HOME)); btn('左（側壁）', () => view(95, 5, null, HOME)); btn('下（下壁）', () => view(10, -80, null, HOME)); btn('後ろ', () => view(180, 0, null, HOME));
  btn('色分け', b => { coded = !coded; b.textContent = coded ? '実物の色' : '色分け'; paint(); });
  let veinMesh = null;
  btn('静脈も見る', b => { if (!veinMesh) return; veinMesh.visible = !veinMesh.visible; b.textContent = veinMesh.visible ? '静脈を消す' : '静脈も見る'; });
  /* 根元（LMT）を見る：LMT・#1・#6・#11 は心耳と肺動脈の陰にあるので、心房と大血管を透かし、上前方から寄って見る */
  const setThru = on => { seeThru = on; dirty = true;
    cover.forEach(m => { m.transparent = on; m.opacity = on ? 0.16 : 1; m.depthWrite = !on; m.needsUpdate = true; }); };
  btn('根元（LMT）を見る', b => {
    if (!seeThru) { setThru(true); b.textContent = '根元を元に戻す'; view(40, 28, 6.2, new THREE.Vector3(...LABELS['5'].p).add(new THREE.Vector3(0, 0.35, 0))); showInfo('5'); }
    else { setThru(false); b.textContent = '根元（LMT）を見る'; view(0, 0, 11, HOME); info.style.display = 'none'; picked = null; paint(); }
  });
  btn('#15 はどこ？', () => { view(10, -80, null, HOME); showInfo('15'); });
  el.appendChild(bar);

  const mat = (hex, o = {}) => { const m = new THREE.MeshPhysicalMaterial(Object.assign({ color: hex, roughness: 0.48, metalness: 0, clearcoat: 0.55, clearcoatRoughness: 0.35, sheen: 0.12, sheenRoughness: 0.6, sheenColor: new THREE.Color(0xffc8b8) }, o)); mats.push(m); return m; };
  const BASE = { 'b-ventricle': REAL.muscle, 'b-ra': REAL.atrium, 'b-la': REAL.atrium, 'b-aorta': REAL.aorta, 'b-pa': REAL.pa, 'b-vc': REAL.vc, 'b-pv': REAL.pv };

  const loader = new GLTFLoader(); loader.setMeshoptDecoder(MeshoptDecoder);
  loader.load(new URL('./heart3d.glb', import.meta.url).href, g => {
    msg.remove();
    const root = g.scene;
    root.traverse(o => {
      if (!o.isMesh) return;
      const nm = (o.name || '').replace(/_\d+$/, '');
      if (nm === 'x-pv' || nm === 'x-pa') { o.visible = false; o.material = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide }); proxy[nm] = o; return; }
      o.geometry.computeVertexNormals();
      if (BASE[nm] != null) { o.material = mat(BASE[nm], nm === 'b-aorta' || nm === 'b-pa' ? { roughness: 0.4, clearcoat: 0.7 } : {}); if (nm !== 'b-ventricle') cover.push(o.material); return; }
      const id = nm.replace(/^s-/, '');
      if (id === 'vein') { o.material = mat(REAL.vein, { roughness: 0.4 }); o.visible = false; veinMesh = o; return; }
      o.material = mat(REAL.artery, { roughness: 0.38, clearcoat: 0.8 });
      if (SYS[id]) segMesh[id] = o;
    });
    heart.add(root);
    ORDER.forEach(id => {
      const L = LABELS[id]; if (!L) return;
      const d = mkLabel(id, CSS[SYS[id]]);
      d.addEventListener('click', e => { e.stopPropagation(); showInfo(id); });
      d.addEventListener('pointerdown', e => e.stopPropagation());
      const o = new CSS2DObject(d); o.position.set(...L.p); heart.add(o);
      labels.push({ o, d, id });
    });
    paint();
  }, undefined, () => { msg.textContent = '模型を読み込めませんでした。電波のよいところで開き直してください。'; });

  /* 心臓の陰に隠れた札は薄くする（カメラから札まで光線を飛ばし、手前に心臓の面があるか見る。
     軽い代わりの形（x_proxy）で調べ、向きが変わったときだけ数える） */
  const proxy = {};
  const ray = new THREE.Raycaster(), wp = new THREE.Vector3(), cd = new THREE.Vector3(), last = new THREE.Vector3(1e9, 0, 0);
  let lastT = 0, dirty = false;
  const fade = () => {
    if (!proxy['x-pv'] || !labels.length) return;
    const now = performance.now();
    if ((camera.position.distanceToSquared(last) < 1e-5 && !dirty) || now - lastT < 120) return;
    dirty = false;
    const occ = seeThru ? [proxy['x-pv']] : [proxy['x-pv'], proxy['x-pa']].filter(Boolean);
    last.copy(camera.position); lastT = now;
    labels.forEach(l => { l.o.getWorldPosition(wp); cd.copy(wp).sub(camera.position); const dist = cd.length(); cd.normalize();
      ray.set(camera.position, cd); ray.far = dist;
      const hit = ray.intersectObjects(occ, false)[0];
      l.d.style.opacity = l.id !== picked && hit && hit.distance < dist - 0.14 ? '0.18' : '1'; });
  };
  const ro = new ResizeObserver(() => { camera.aspect = W() / H(); camera.updateProjectionMatrix(); renderer.setSize(W(), H()); lr.setSize(W(), H()); });
  ro.observe(el);
  let alive = true;
  const stop = () => { alive = false; ro.disconnect(); renderer.dispose(); pm.dispose(); };
  const loop = () => {
    if (!alive) return;
    if (!el.isConnected) { stop(); return; }
    controls.update(); fade(); renderer.render(scene, camera); lr.render(scene, camera);
    requestAnimationFrame(loop);
  };
  loop();
  return { dispose() { stop(); el.innerHTML = ''; } };
}
