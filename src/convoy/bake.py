"""Prepare tevy's CC0 LOD1 models for the standalone WebGL 1 card."""
import base64
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.spatial.transform import Rotation
from scipy.interpolate import PchipInterpolator
from tack import fit_tack

ROOT = Path(__file__).resolve().parent / 'build'
def encoded(array):
    return base64.b64encode(array.tobytes()).decode('ascii')

def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1.e-10)

class Model:
    def __init__(self, name):
        self.dir = ROOT / name
        self.doc = json.loads((self.dir / 'mesh.json').read_text())
        self.buf = (self.dir / 'mesh.bin').read_bytes()
        self.nodes = self.doc['nodes']
        self.by_name = {n['name']: i for i,n in enumerate(self.nodes)}
        self.prim = self.doc['meshes'][0]['primitives'][0]
        skin = self.doc['skins'][0]
        self.joints = skin['joints']
        self.ibm = self.read(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        self.base = []
        for n in self.nodes:
            m = np.eye(4)
            m[:3,:3] = Rotation.from_quat(n.get('rotation',[0,0,0,1])).as_matrix() @ np.diag(n.get('scale',[1,1,1]))
            m[:3,3] = n.get('translation',[0,0,0])
            self.base.append(m)
        self.parents = {c:i for i,n in enumerate(self.nodes) for c in n.get('children',[])}
        self.rest = self.world(self.base)
        self.indices = self.read(self.prim['indices']).reshape(-1)
        self.joint_ids = self.attr('JOINTS_0').astype(int)
        w = self.attr('WEIGHTS_0')
        self.weights = w/w.sum(axis=1)[:,None]

    def read(self, i):
        a = self.doc['accessors'][i]
        v = self.doc['bufferViews'][a['bufferView']]
        dt = np.dtype({5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']])
        cols = {'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16,'SCALAR':1}[a['type']]
        data = np.ndarray((a['count'],cols),dt,self.buf,v['byteOffset']+a.get('byteOffset',0),strides=(v.get('byteStride',dt.itemsize*cols),dt.itemsize))
        return np.maximum(data.astype(float)/np.iinfo(dt).max,-1) if a.get('normalized') else data

    def attr(self,key):
        return self.read(self.prim['attributes'][key])

    def world(self, local):
        world = np.zeros((len(local),4,4))
        def update(i, parent):
            world[i] = parent @ local[i]
            for c in self.nodes[i].get('children',[]): update(c,world[i])
        for i in range(len(local)):
            if i not in self.parents: update(i,np.eye(4))
        return world

    def vertices(self,pose):
        skin = pose[self.joints] @ self.ibm
        m = (skin[self.joint_ids] * self.weights[:,:,None,None]).sum(axis=1)
        p = np.einsum('vij,vj->vi',m[:,:3,:3],self.attr('POSITION'))+m[:,:3,3]
        n = unit(np.einsum('vij,vj->vi',m[:,:3,:3],self.attr('NORMAL')))
        return p,n

    def aim(self, local, bone, child, direction):
        world=self.world(local)
        i=self.by_name[bone]
        before=unit(world[self.by_name[child],:3,3]-world[i,:3,3])
        after=unit(np.asarray(direction))
        axis=np.cross(before,after)
        angle=np.arctan2(np.linalg.norm(axis),np.dot(before,after))
        rotation=Rotation.from_rotvec(unit(axis)*angle).as_matrix()
        changed=world[i].copy()
        changed[:3,:3]=rotation@changed[:3,:3]
        local[i]=np.linalg.inv(world[self.parents[i]])@changed

    def texture(self, role):
        w,h=json.loads((self.dir/(role+'.json')).read_text())
        im=Image.frombytes('RGBA',(w,h),(self.dir/(role+'.rgba')).read_bytes()).convert('RGB')
        im.thumbnail((1024,1024),Image.Resampling.LANCZOS)
        out=io.BytesIO()
        im.save(out,'WEBP',quality=91 if role=='color' else 86,method=6)
        return 'data:image/webp;base64,'+encoded(np.frombuffer(out.getvalue(),dtype=np.uint8))

def transform(mat, points):
    return points @ mat[:3,:3].T + mat[:3,3]

def prepare_santa(m):
    pose=[v.copy() for v in m.base]
    for side,sgn in [('L',1),('R',-1)]:
        for bone,child,direction in [
            ('thigh','calf',[.26*sgn,-.20,1]),('calf','foot',[.015*sgn,-1,.075]),('foot','toe',[.05*sgn,-.18,1]),
            ('upperarm','forearm',[.52*sgn,-.65,.87]),('forearm','hand',[.16*sgn,.16,1]),
            ('hand','index_01',[.015*sgn,-.28,1])]:
            m.aim(pose,bone+'_'+side,child+'_'+side,direction)
    posed=m.world(pose)
    rig=np.eye(4)
    rig[:3,:3]=Rotation.from_euler('y',-61,degrees=True).as_matrix()*1.10
    rig[:3,3]=[.10,-.39,-.01]
    p,n=m.vertices(posed)
    def part_weight(parent):
        root=m.by_name[parent]
        def member(i):
            return i==root or i in m.parents and member(m.parents[i])
        mask=np.array([member(i) for i in m.joints])
        return (mask[m.joint_ids]*m.weights).sum(axis=1)[:,None]
    # Broaden the face, hat and velvet coat into the silhouette of a storybook toy.
    neck=posed[m.by_name['neck'],:3,3]
    head=part_weight('head')
    p+=(p-neck)*head*np.array([.29,.14,.18])
    belly=np.exp(-((p[:,1]-1.15)/.27)**2)[:,None]
    p[:,0:1]*=1+.19*belly
    p[:,2:3]+=.043*belly
    chosen=['hips','spine','chest','neck','head','shoulder_L','upperarm_L','forearm_L','hand_L',
            'thumb_01_L','index_01_L','middle_01_L','ring_01_L','pinky_01_L','upperarm_R','forearm_R']
    chosen_ids=[m.by_name[n] for n in chosen]
    def nearest(i):
        return chosen_ids.index(i) if i in chosen_ids else nearest(m.parents[i])
    ids=np.array([nearest(i) for i in m.joints])[m.joint_ids]
    # Each channel has its own timing. The index and thumb open across the release at 2.15 s.
    def track(times,values):
        fn=PchipInterpolator(times,values)
        return lambda t:float(fn(np.clip(t,times[0],times[-1])))
    lean=track([-1.85,-1.2,-.05,.70,1.44,2.18,2.62,3.55],[0,0,.50,.63,.56,1,.82,0])
    reach=track([-1.85,-.8,.0,.72,1.38,1.72,2.18,2.42,3.55],[0,0,.13,.58,1,.89,-.40,-.68,0])
    elbow=track([-1.85,-.7,.1,.87,1.49,1.86,2.23,2.61,3.55],[0,0,.05,.58,1,.80,-.72,-.83,0])
    wrist=track([-1.85,-.1,.6,1.52,1.86,2.10,2.33,2.66,3.55],[0,0,.13,.82,1,.44,-1,-.51,0])
    gaze=track([-1.85,-1.2,-.2,.65,1.45,2.18,2.75,3.55],[0,0,.8,1,.52,.86,1,.25])
    fingers=track([-1.85,1.94,2.05,2.16,2.30,2.7,3.55],[.88,.88,1,.33,0,.05,.66])
    def marker(world,name):
        return transform(rig,world[m.by_name[name],:3,3])
    times=np.linspace(-1.85,3.55,217)
    mats=[];anchors=[]
    for t in times:
        a,b,e,w,g,f=lean(t),reach(t),elbow(t),wrist(t),gaze(t),fingers(t)
        angles={'spine':[6*a,-6*a,11*a],'chest':[6*a,-9*a,13*a],
                'neck':[0,10*g,4*g],'head':[-2*g,11*g,13*g],
                'shoulder_L':[2*b,6*b,-9*b],'upperarm_L':[-15*b,11*b,-33*b],
                'forearm_L':[8*e,-9*e,-30*e],'hand_L':[7*w,11*w,-24*w],
                'upperarm_R':[-5*a,4*a,-12*a],'forearm_R':[0,4*a,-5*a],
                'thumb_01_L':[-20*f,12*f,6*f]}
        for k,which in enumerate(['index','middle','ring','pinky']):
            angles[which+'_01_L']=[(19+k*3)*f,-4*f,(20+k*2)*f]
        local=pose_rotations(m,pose,posed,rig,angles)
        world=m.world(local)
        skin=rig@world[chosen_ids]@np.linalg.inv(posed[chosen_ids])@np.linalg.inv(rig)
        mats.append(skin[:,:3,:])
        # Seat the kernel between thumb and index. The moving reins use the other hand.
        contact=.58*marker(world,'index_03_L')+.42*marker(world,'thumb_03_L')
        anchors.append([contact,marker(world,'index_02_R'),marker(world,'neck')])
    info={'clip':encoded(np.asarray(mats,dtype='<f4')),'anchors':encoded(np.asarray(anchors,dtype='<f4')),
          'joints':len(chosen),'start':float(times[0]),'end':float(times[-1]),'frames':len(times)}
    return transform(rig,p),unit(n@rig[:3,:3].T),ids,m.weights,info

def pose_rotations(m, base, world, rig, angles):
    local=[v.copy() for v in base]
    for name,xyz in angles.items():
        i=m.by_name[name]
        axes=rig[:3,:3]@world[i,:3,:3]
        rot=Rotation.from_euler('xyz',xyz,degrees=True).as_matrix()
        local[i][:3,:3]=base[i][:3,:3]@np.linalg.solve(axes,rot@axes)
    return local

def prepare_reindeer(m):
    rig=np.eye(4);rig[:3,:3]=Rotation.from_euler('y',-90,degrees=True).as_matrix()*1.15
    rig[:3,3]=[.025,-.88,0]
    p,n=m.vertices(m.rest)
    # Emphasize the neck and crown without changing the leg attachments.
    skull=m.rest[m.by_name['head'],:3,3]
    upper=np.clip((p[:,1:2]-1.06)/.27,0,1)
    p+=(p-skull)*upper*np.array([.24,.035,.11])
    frames=[]
    for phase in np.linspace(0,2*np.pi,49):
        angles={}
        for sign,side in [(1,'L'),(-1,'R')]:
            swing=phase+sign*.29
            fore=np.cos(swing)
            fold=(.5+.5*np.sin(swing))**1.6
            hind=np.cos(swing-.98)
            gather=(.5+.5*np.sin(swing-1.15))**1.35
            # Stretch, gather, then hang in the air. The rear pair follows the shoulders.
            for name,rz in [('upperarm',-8-26*fore),('forearm',-7-9*fore),
                            ('front_cannon',8+50*fold),('front_hoof',6+15*fold),
                            ('thigh',12+25*hind),('shin',-8-23*gather),
                            ('hind_cannon',3-19*gather),('hind_hoof',-7+11*hind)]:
                angles[name+'_'+side]=[0,0,rz]
            angles['ear_'+side]=[5*np.sin(phase+.4*sign),sign*3*np.cos(phase),1]
        angles.update(spine1=[0,0,2.5*np.sin(phase)],neck=[0,0,-8-3*np.sin(phase-.35)],
                      head=[0,2*np.sin(phase-.6),3+2*np.sin(phase-.75)],tail=[0,3*np.sin(phase),-9-8*np.cos(phase)])
        pose=m.world(pose_rotations(m,m.base,m.rest,rig,angles))
        matrices=rig@pose[m.joints]@np.linalg.inv(m.rest[m.joints])@np.linalg.inv(rig)
        frames.append(matrices[:,:3,:])
    info={'gait':encoded(np.asarray(frames,dtype='<f4')),'joints':len(m.joints),'frames':len(frames),'duration':1.54,
          'chest':m.joints.index(m.by_name['chest'])}
    return transform(rig,p),unit(n@rig[:3,:3].T),m.joint_ids,m.weights,info

def write_model(name):
    m=Model(name)
    p,n,ids,w,info=(prepare_santa if name=='santa' else prepare_reindeer)(m)
    # Tightly packed vertex stream. A single position and UV set is shared by
    # every pose. Only the small set of joint transforms changes while playing.
    verts=np.zeros(len(p),dtype=[('p','<f4',3),('n','<i2',3),('uv','<u2',2),('j','u1',4),('w','u1',4),('padding','u1',2)])
    verts['p']=p;verts['n']=np.rint(n*32767);verts['uv']=np.rint(m.attr('TEXCOORD_0')*65535)
    verts['j']=ids;verts['w']=np.rint(w*255)
    indices=m.indices
    if name=='reindeer':
        verts,indices=fit_tack(verts,indices,info)
    info.update(vertices=encoded(verts),indices=encoded(indices.astype('<u2')),color=m.texture('color'),normal=m.texture('normal'))
    return info

if __name__=='__main__':
    result={name:write_model(name) for name in ['santa','reindeer']}
    entry = ROOT.parents[2] / 'index.html'
    page = entry.read_text(encoding='utf-8')
    marker = '<script type="application/json" id="convoy-models">'
    if page.count(marker) != 1:
        raise ValueError('Could not locate the embedded convoy')
    before, rest = page.split(marker)
    _, after = rest.split('</script>', 1)
    payload = json.dumps(result, separators=(',', ':'))
    entry.write_bytes((before + marker + payload + '</script>' + after).encode('utf-8'))
    print('Baked poses:',[(k,v['joints'],v['frames']) for k,v in result.items()])
