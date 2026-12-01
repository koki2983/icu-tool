import json,numpy as np
from scipy.spatial import cKDTree
import trimesh
O='/tmp/bp3d/obj/'
cl={k:np.array(v) for k,v in json.load(open('cl.json')).items()}
def V(fid):
    m=trimesh.load(O+fid+'.obj',force='mesh',process=False);v=m.vertices;return np.c_[v[:,0],v[:,2],-v[:,1]]
def param(trunk,fid):
    c=cl[trunk];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];s/=s[-1]
    v=V(fid);t=cKDTree(c);d,i=t.query(v);j=i[d.argmin()];return round(float(s[j]),3),round(float(d.min()),1)
# RCA trunk oriented ostium first: reverse if needed
for k,ost in [('FJ2723',[4,1250,136]),('FJ2631',[35,1257,121]),('FJ2649',[37,1253,119])]:
    if np.linalg.norm(cl[k][0]-ost)>np.linalg.norm(cl[k][-1]-ost): cl[k]=cl[k][::-1]
json.dump({k:v.tolist() for k,v in cl.items()},open('cl.json','w'))
for f in ['FJ2670','FJ2671','FJ2672','FJ2692','FJ2693','FJ2714']: print('RCA',f,param('FJ2723',f))
for f in ['FJ2734','FJ2733','FJ2732','FJ2642','FJ2635','FJ2638','FJ2639','FJ2640','FJ2643','FJ2645','FJ2646','FJ2641','FJ2699','FJ2700']: print('LAD',f,param('FJ2631',f))
for f in ['FJ2650','FJ2651','FJ2652','FJ2653','FJ2654']: print('LCX',f,param('FJ2649',f))
for f in ['FJ2638','FJ2639','FJ2640']:
    v=V(f);
    for g in ['FJ2635','FJ2636','FJ2637','FJ2642','FJ2633','FJ2634']:
        print(f,g,round(float(cKDTree(V(g)).query(v)[0].min()),1))
