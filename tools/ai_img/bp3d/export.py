# 使い方：python3 export.py conf.json → out.glb と anchors.json
# BodyParts3D の obj を集めて、群（group）ごとに色の付いた glb にする。札の位置（anchor）は部品の中ほどの点
import sys,json,re,numpy as np,trimesh,fast_simplification as fs
C=json.load(open(sys.argv[1]));O='/tmp/bp3d/obj2/'
def load(fid):
    try: m=trimesh.load(O+fid+'.obj',force='mesh',process=False)
    except Exception: m=trimesh.load('/tmp/bp3d/obj/'+fid+'.obj',force='mesh',process=False)
    v=m.vertices;return trimesh.Trimesh(np.c_[v[:,0],v[:,2],-v[:,1]],m.faces,process=True)
def simp(m,target):
    if len(m.faces)<=target: return m
    v,f=fs.simplify(m.vertices.astype(np.float32),m.faces.astype(np.int32),target_reduction=1-target/len(m.faces))
    return trimesh.Trimesh(v,f,process=True)
sc=trimesh.Scene();anch={};allv=[]
cache={}
for g in C['groups']:
    ms=[cache.setdefault(f,load(f)) for f in g['ids']]
    m=trimesh.util.concatenate(ms)
    if g.get('target'): m=simp(m,g['target'])
    sc.add_geometry(m,node_name='g-'+g['name'],geom_name='g-'+g['name']);allv.append(m.vertices)
for a in C.get('anchors',[]):
    m=trimesh.util.concatenate([cache.setdefault(f,load(f)) for f in a['ids']])
    v=m.vertices;c=v.mean(0)
    if 'pick' in a: # 'top','bottom','front','back','left','right' 方向の端に寄せる
        ax={'top':(1,1),'bottom':(1,-1),'front':(2,1),'back':(2,-1),'left':(0,1),'right':(0,-1)}[a['pick']]
        k=np.argsort(v[:,ax[0]]*ax[1])[-max(3,len(v)//20):];c=v[k].mean(0)
    _,i=trimesh.proximity.ProximityQuery(m).vertex(c);p=v[i]
    anch[a['name']]=p.round(2).tolist()
V=np.vstack(allv);json.dump({'anchors':anch,'center':((V.min(0)+V.max(0))/2).round(2).tolist(),'size':(V.max(0)-V.min(0)).round(2).tolist()},open(C['out']+'.json','w'),ensure_ascii=False)
sc.export(C['out']+'.glb');print(C['out'],sum(len(g.faces) for g in sc.geometry.values()),'faces')
