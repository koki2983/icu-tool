# BodyParts3D の心臓・冠動脈から、アプリ用の模型（glb）と札の位置（json）を作る
import trimesh,json,numpy as np,re,fast_simplification as fs
from scipy.spatial import cKDTree
O='/tmp/bp3d/obj/'
def name(fid): return re.search(r'English name : (.*)',open(O+fid+'.obj').read()).group(1).strip()
def load(fid):
    m=trimesh.load(O+fid+'.obj',force='mesh',process=False)
    v=m.vertices; m=trimesh.Trimesh(np.c_[v[:,0],v[:,2],-v[:,1]],m.faces,process=True)
    return m
def simp(m,ratio=None,target=None):
    if target and len(m.faces)<=target: return m
    r=ratio if ratio is not None else 1-target/len(m.faces)
    if r<=0: return m
    v,f=fs.simplify(m.vertices.astype(np.float32),m.faces.astype(np.int32),target_reduction=r)
    return trimesh.Trimesh(v,f,process=True)
def clip(m,axis,lo=None,hi=None):
    c=m.triangles_center[:,axis];sel=np.ones(len(c),bool)
    if lo is not None: sel&=c>=lo
    if hi is not None: sel&=c<=hi
    return m.submesh([np.where(sel)[0]],append=True)
cl={k:np.array(v) for k,v in json.load(open('cl.json')).items()}
def cparam(c):
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];return s/s[-1]
def split(fid,cuts,names):
    m=load(fid);c=cl[fid];s=cparam(c);t=cKDTree(c)
    fc=m.triangles_center;_,i=t.query(fc);p=s[i]
    out={}
    edges=[0]+cuts+[1.01]
    for a,b,nm in zip(edges[:-1],edges[1:],names):
        sel=(p>=a)&(p<b);out[nm]=m.submesh([np.where(sel)[0]],append=True)
    return out
def cat(ms): return trimesh.util.concatenate([m for m in ms if m is not None and len(m.faces)])
art=json.load(open('prev.json'))['art']
A=lambda pat:[k for k,v in art.items() if re.search(pat,v)]
G={}
# 右冠動脈：#1〜#3 と、十字部より先（#4AV）
r=split('FJ2723',[0.235,0.471,0.808],['1','2','3','4AVt'])
G['1'],G['2'],G['3']=r['1'],r['2'],r['3']
G['4PD']=cat([load(k) for k in A('Posterior interventricular branch')])
G['4AV']=cat([r['4AVt']]+[load(k) for k in A('First posterior ventricular')])
G['rca_minor']=cat([load(k) for k in A('Right conus|First anterior ventricular|Marginal branch of right')])
G['5']=load('FJ2737')
l=split('FJ2631',[0.34,0.49],['6','7','8']);G.update(l)
G['9']=cat([load(k) for k in ['FJ2642','FJ2648','FJ2633','FJ2634']])
G['10']=cat([load(k) for k in ['FJ2635','FJ2636','FJ2637','FJ2638','FJ2639','FJ2640']])
G['lad_minor']=cat([load(k) for k in A('Conus branch of anterior|right anterior branch of anterior')])
x=split('FJ2649',[0.5],['11','13a']);G['11']=x['11']
G['13']=cat([x['13a'],load('FJ2650')])
G['12']=cat([load('FJ2653'),load('FJ2654')])
G['14']=cat([load('FJ2651'),load('FJ2652')])
veins=['FJ2655','FJ2656']+['FJ%d'%i for i in list(range(2678,2692))+list(range(2701,2714))+[2724,2725,2727,2728,2729,2730,2731]]
G['vein']=cat([load(k) for k in veins])
# 土台
B={}
B['ventricle']=simp(load('FJ2428'),target=26000)
B['ra']=simp(load('FJ2439'),target=7000)
B['la']=simp(load('FJ2438'),target=4500)
B['aorta']=cat([load('FJ3413'),load('FJ3411')])
B['pa']=load('FJ2966')
B['vc']=load('FJ3645')
B['pv']=cat([load(k) for k in ['FJ2925','FJ2955','FJ3020','FJ3040']])
# 中心と大きさ（心室の箱の中心、1 単位 = 40 mm）
vb=B['ventricle'].bounds;C=(vb[0]+vb[1])/2;C[1]+=12;S=1/40
for d in (G,B):
    for k,m in d.items():
        m.apply_translation(-C);m.apply_scale(S)
for k in list(G):
    if len(G[k].faces)>3000: G[k]=simp(G[k],ratio=0.45)
for k in ['aorta','pa','vc','pv']: B[k]=simp(B[k],ratio=0.3)
# 札の位置：区域の中ほど。向き（外向き）は心室の面の法線
vent=B['ventricle'];vt=cKDTree(vent.vertices);vn=vent.vertex_normals
def mid(m):
    c=m.vertices;ctr=c.mean(0);_,i=cKDTree(c).query(ctr);return c[i]
lab={}
def trunkmid(fid,a,b):
    c=cl[fid];s=cparam(c);j=np.argmin(np.abs(s-(a+b)/2));return (c[j]-C)*S
lab['1']=trunkmid('FJ2723',0,0.235);lab['2']=trunkmid('FJ2723',0.235,0.471);lab['3']=trunkmid('FJ2723',0.471,0.808)
lab['6']=trunkmid('FJ2631',0,0.34);lab['7']=trunkmid('FJ2631',0.34,0.49);lab['8']=trunkmid('FJ2631',0.62,0.75)
lab['11']=trunkmid('FJ2649',0.15,0.35);lab['13']=trunkmid('FJ2649',0.6,0.95)
for k in ['4PD','4AV','5','9','10','12','14']:
    big=G[k].split(only_watertight=False);big=max(big,key=lambda q:len(q.faces)) if len(big) else G[k]
    lab[k]=mid(big)
lab['4PD']=(cl['FJ2692'][len(cl['FJ2692'])//3]-C)*S if 'FJ2692' in cl else lab['4PD']
out={}
for k,p in lab.items():
    _,i=vt.query(p);n=vn[i];out[k]={'p':np.round(p+n*0.06,4).tolist(),'n':np.round(n,3).tolist()}
json.dump(out,open('labels.json','w'))
# 札が隠れているかを調べる軽い形：心室（x-pv）と、心房・大血管（x-pa）を分ける（「根元を見る」で心房・大血管を透かすため）
sc=trimesh.Scene()
sc.add_geometry(simp(B['ventricle'],target=3500),node_name='x-pv',geom_name='x-pv')
sc.add_geometry(simp(cat([B['ra'],B['la'],B['aorta'],B['pa'],B['vc'],B['pv']]),target=2500),node_name='x-pa',geom_name='x-pa')
for k,m in B.items(): sc.add_geometry(m,node_name='b-'+k,geom_name='b-'+k)
for k,m in G.items(): sc.add_geometry(m,node_name='s-'+k,geom_name='s-'+k)
sc.export('heart_raw.glb')
print({k:len(m.faces) for k,m in {**B,**G}.items()})
print(sum(len(m.faces) for m in {**B,**G}.values()))
