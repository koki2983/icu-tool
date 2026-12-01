import trimesh,json,numpy as np,re
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import minimum_spanning_tree,shortest_path
from scipy.sparse import coo_matrix
O='/tmp/bp3d/obj/'
info=json.load(open('prev.json'))['art']
def V(fid):
    m=trimesh.load(O+fid+'.obj',force='mesh',process=False);v=m.vertices;return np.c_[v[:,0],v[:,2],-v[:,1]]
P={k:V(k) for k in info}
T={k:cKDTree(v) for k,v in P.items()}
def centerline(v,step=1.5):
    q=np.round(v/step);_,inv=np.unique(q,axis=0,return_inverse=True);inv=inv.ravel()
    c=np.array([v[inv==i].mean(0) for i in range(inv.max()+1)])
    t=cKDTree(c);pairs=t.query_pairs(step*2.5,output_type='ndarray')
    d=np.linalg.norm(c[pairs[:,0]]-c[pairs[:,1]],axis=1)
    n=len(c);G=coo_matrix((d,(pairs[:,0],pairs[:,1])),shape=(n,n))
    M=minimum_spanning_tree(G);M=M+M.T
    D0=shortest_path(M,indices=0);a=np.nanargmax(np.where(np.isinf(D0),-1,D0))
    Da,pred=shortest_path(M,indices=a,return_predecessors=True);b=np.nanargmax(np.where(np.isinf(Da),-1,Da))
    path=[b]
    while path[-1]!=a: path.append(pred[path[-1]])
    return c[path]
res={}
for k in info:
    cl=centerline(P[k]); res[k]=cl
# adjacency
keys=list(info)
adj=[]
for i,a in enumerate(keys):
    for b in keys[i+1:]:
        d,_=T[b].query(P[a],k=1)
        if d.min()<1.2: adj.append((a,b,round(float(d.min()),2)))
for a,b,d in adj: print(a[4:],b[4:],d,'|',info[a][:30],'|',info[b][:30])
json.dump({k:v.round(2).tolist() for k,v in res.items()},open('cl.json','w'))
for k in ['FJ2723','FJ2631','FJ2649','FJ2737']:
    cl=res[k];L=np.linalg.norm(np.diff(cl,axis=0),axis=1).sum();print(k,len(cl),round(L,1),cl[0].round(0),cl[-1].round(0))
