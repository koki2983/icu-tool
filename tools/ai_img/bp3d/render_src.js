import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
window.go=async function(R){
  const W=R.w,H=R.h;const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setSize(W,H);r.setPixelRatio(1);
  r.toneMapping=R.tone==='none'?THREE.NoToneMapping:THREE.ACESFilmicToneMapping;r.toneMappingExposure=R.exposure||1.0;document.body.appendChild(r.domElement);
  const sc=new THREE.Scene();sc.background=new THREE.Color('#ffffff');
  const pm=new THREE.PMREMGenerator(r);sc.environment=pm.fromScene(new RoomEnvironment(),0.04).texture;sc.environmentIntensity=R.env||0.6;
  const info=await (await fetch(R.name+'.json')).json();const c=new THREE.Vector3(...(R.center||info.center));
  const cam=R.ortho?new THREE.OrthographicCamera(-R.ortho*W/H,R.ortho*W/H,R.ortho,-R.ortho,1,5000):new THREE.PerspectiveCamera(R.fov||25,W/H,1,5000);sc.add(cam);
  const d=new THREE.DirectionalLight(0xffffff,R.key||1.6);d.position.set(0.6,1,1.4);cam.add(d);
  sc.add(new THREE.HemisphereLight(...(R.hemi||[0xffffff,0x665555,0.45])));
  const g=await new GLTFLoader().loadAsync(R.name+'.glb');sc.add(g.scene);
  g.scene.traverse(o=>{if(!o.isMesh)return;const n=o.name.replace(/_\d+$/,'').replace(/^g-/,'');const s=R.style[n]||{};o.geometry.computeVertexNormals();
    o.material=new THREE.MeshPhysicalMaterial({color:s.color||'#ccc',roughness:s.rough??0.5,clearcoat:s.clear??0.4,clearcoatRoughness:0.35,transparent:(s.opacity??1)<1,opacity:s.opacity??1,depthWrite:(s.opacity??1)>=1,sheen:0.15,sheenColor:new THREE.Color('#fff0e8')});
    o.renderOrder=s.order||0;});
  const dir=new THREE.Vector3(...R.dir).normalize();cam.up.set(...(R.up||[0,1,0]));
  cam.position.copy(c).add(dir.multiplyScalar(R.dist||600));cam.lookAt(c);cam.updateMatrixWorld();cam.updateProjectionMatrix();
  r.render(sc,cam);
  const out={};for(const [k,p] of Object.entries(info.anchors)){const v=new THREE.Vector3(...p).project(cam);out[k]=[Math.round((v.x+1)/2*W),Math.round((1-v.y)/2*H)];}
  window.result=out;window.done=1;};
