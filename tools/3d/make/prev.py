import trimesh,glob,re,json,numpy as np
O='/tmp/bp3d/obj/'
def name(f): return re.search(r'English name : (.*)',open(f).read()).group(1).strip()
def load(fid):
    m=trimesh.load(O+fid+'.obj',force='mesh',process=False)
    v=m.vertices.copy(); m.vertices=np.c_[v[:,0],v[:,2],-v[:,1]]
    return m
files=sorted(glob.glob(O+'*.obj'))
info={}
for f in files:
    fid=f.split('/')[-1][:-4]; info[fid]=name(f)
art=[k for k,v in info.items() if ('artery' in v.lower() or 'branch' in v.lower() or 'interventricular' in v.lower()) and 'vein' not in v.lower()]
sc=trimesh.Scene()
base=['FJ2428','FJ2439','FJ2438','FJ3413','FJ3411','FJ2966','FJ3645']
cen={}
for fid in base+art:
    m=load(fid); sc.add_geometry(m,node_name=fid,geom_name=fid); cen[fid]=m.vertices.mean(0).tolist()
sc.export('prev.glb')
json.dump({'art':{k:info[k] for k in art},'cen':cen},open('prev.json','w'),ensure_ascii=False)
for k in sorted(art): print(k,info[k],np.round(cen[k],0))
