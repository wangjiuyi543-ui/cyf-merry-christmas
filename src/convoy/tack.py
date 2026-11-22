"""Fit leather bands and brass keepers to the actual skinned reindeer mesh."""
import base64
import numpy as np


def fit_tack(verts, indices, info):
    points = verts['p'].astype(float)
    faces = indices.reshape(-1, 3)
    triangles = points[faces]
    e1, e2 = triangles[:, 1]-triangles[:, 0], triangles[:, 2]-triangles[:, 0]
    joints, weights = verts['j'], verts['w'].astype(float)
    weights /= weights.sum(axis=1, keepdims=True)
    added, polygons, anchors = [], [], []

    def on_hide(origin, direction):
        # Cast from inside the body to the first surface and interpolate its skin weights.
        h = np.cross(direction, e2)
        det = np.einsum('ij,ij->i', e1, h)
        inv = np.divide(1., det, out=np.zeros_like(det), where=np.abs(det)>1e-10)
        delta = origin-triangles[:, 0]
        u = inv*np.einsum('ij,ij->i', delta, h)
        q = np.cross(delta, e1)
        v = inv*(q@direction)
        t = inv*np.einsum('ij,ij->i', e2, q)
        t[(u<0)|(v<0)|(u+v>1)|(t<1e-6)] = np.inf
        k = np.argmin(t)
        if not np.isfinite(t[k]):
            raise ValueError(f'No hide at {origin}, direction {direction}')
        corners = faces[k]
        w = np.bincount(joints[corners].ravel(),
                        (weights[corners]*np.array([1-u[k]-v[k], u[k], v[k]])[:, None]).ravel(),
                        minlength=info['joints'])
        ids = np.argsort(w)[-4:]
        quantized = np.rint(255*w[ids]/w[ids].sum()).astype(int)
        quantized[-1] += 255-quantized.sum()
        return origin+t[k]*direction, ids, quantized

    def vertex(p, n, bind, finish):
        idx = len(verts)+len(added)
        added.append((p, np.rint(n/np.linalg.norm(n)*32767), [0, 0], *bind, [finish, 0]))
        return idx

    def quad(a,b,c,d):
        polygons.extend((a,b,c,a,c,d))

    def band(x, y, slope, width, offset, finish):
        # Each bevel/edge also samples the hide, so the ribbon follows the breast and back.
        normal = np.array([1., -slope, 0.])/np.hypot(1., slope)
        def sample(angle, across):
            radial = np.array([slope*np.sin(angle), np.sin(angle), np.cos(angle)])
            radial /= np.linalg.norm(radial)
            p, ids, w = on_hide(np.array([x,y,0.])+normal*across, radial)
            return p+radial*offset, radial, (ids,w)
        rings = []
        for angle in np.arange(64)*2*np.pi/64:
            rings.append([sample(angle, width*k) for k in [-.50,-.41,.41,.50]])
        for i, ring in enumerate(rings):
            other = rings[(i+1)%len(rings)]
            for j in range(3):
                color = finish if j==1 else 2
                quad(*(vertex(*item,color) for item in (ring[j],ring[j+1],other[j+1],other[j])))
        return [sample(a,0) for a in [0,np.pi]]

    def keeper(contact, side, radius, clearance, bit=False):
        base, outward, bind = contact
        center = base+outward*clearance
        axis = np.array([0.,0.,side]) if bit else np.array([1.,0.,0.])
        y = np.array([0.,1.,0.])
        z = np.cross(axis,y)
        ring = []
        for a in np.arange(16)*2*np.pi/16:
            spoke = y*np.cos(a)+z*np.sin(a)
            rim = center+radius*spoke
            loop = []
            for b in np.arange(8)*2*np.pi/8:
                n = spoke*np.cos(b)+axis*np.sin(b)
                loop.append(vertex(rim+n*.0065,n,bind,3))
            ring.append(loop)
        for i in range(16):
            for j in range(8):
                quad(ring[i][j],ring[(i+1)%16][j],ring[(i+1)%16][(j+1)%8],ring[i][(j+1)%8])
        # A short folded leather tab runs from the band to the inside rim of the ring.
        front = base-outward*.003
        end = center+np.array([0.,radius,0.]) if bit else center-outward*radius
        span = end-front
        across = np.array([1.,0.,0.])
        thin = np.cross(span,across)
        thin /= np.linalg.norm(thin)
        corners = []
        for p in [front,end]:
            corners.append([vertex(p+.014*dx*across+.006*dy*thin,dy*thin,bind,1)
                            for dx,dy in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        for i in range(4):
            quad(corners[0][i],corners[1][i],corners[1][(i+1)%4],corners[0][(i+1)%4])
        anchor = center+np.array([radius,0.,0.]) if bit else center
        anchors.append((anchor,*bind))

    for kind, (x,y,slope,width,offset,finish,radius,clearance) in enumerate([
        (-.505,.185,.55,.077,.008,1,.041,.073),  # breast collar
        (.30,.135,-.10,.040,.008,4,.032,.054),   # flank keepers
        (-.952,.225,-.32,.035,.006,4,.026,.021)  # noseband
    ]):
        contacts = band(x,y,slope,width,offset,finish)
        for side,contact in zip([1,-1],contacts):
            keeper(contact,side,radius,clearance,bit=kind==2)

    # Cheekpieces join the noseband to a narrow crownpiece behind the eyes.
    band(-.73,.39,.20,.025,.007,4)
    for side in [1,-1]:
        direction=np.array([0.,0.,float(side)])
        previous=None
        for t in np.linspace(0,1,20):
            x=-.952+.222*t
            y=.225+.165*t-.018*np.sin(np.pi*t)
            edge=[]
            for k in [-1,1]:
                p,ids,w=on_hide(np.array([x-.005*k,y+.008*k,0]),direction)
                edge.append(vertex(p+.009*direction,direction,(ids,w),4))
            if previous is not None:
                quad(previous[0],previous[1],edge[1],edge[0])
            previous=edge

    # The cornea spans the shallow hollow in the source mesh. The orbital rim
    # follows the hide; interpolating its skin weights keeps both eyes seated.
    for side in [1,-1]:
        outward=np.array([0.,0.,float(side)])
        loops=[]; bindings=[]
        radii=[.008,.27,.49,.68,.83,.91,1.,1.09]
        for r in radii:
            loop=[]; bind=[]
            for a in np.arange(32)*2*np.pi/32:
                dx=.039*r*np.cos(a)
                dy=.024*r*np.sin(a)*(.68+.32*abs(np.sin(a)))+.32*dx
                x=-.824+dx-.003*(1-r)
                y=.390+dy
                p,ids,w=on_hide(np.array([x,y,0.]),outward)
                # A shallow transparent-looking dome and a raised upper lid.
                raised=.004+.022*max(0.,1-r*r)+.005*max(0.,np.sin(a))*np.exp(-((r-.94)/.13)**2)
                loop.append(p+raised*outward);bind.append((ids,w))
            loops.append(np.asarray(loop));bindings.append(bind)
        loops=np.array(loops)
        for i in range(len(radii)-1):
            for j in range(32):
                ids=[]
                for k,l in [(i,j),(i+1,j),(i+1,(j+1)%32),(i,(j+1)%32)]:
                    radial=loops[min(k+1,len(radii)-1),l]-loops[max(0,k-1),l]
                    tangent=loops[k,(l+1)%32]-loops[k,(l-1)%32]
                    n=side*np.cross(radial,tangent)
                    finish=7 if i<2 else 6 if i<4 else 5 if i==4 else 8
                    ids.append(vertex(loops[k,l],n,bindings[k][l],finish))
                quad(*ids)

    gait = np.frombuffer(base64.b64decode(info['gait']),'<f4').reshape(-1,info['joints'],3,4)
    pins = []
    for anchor, ids, w in anchors:
        matrix = np.einsum('fkij,k->fij',gait[:,ids],w/255)
        pins.append(matrix@np.append(anchor,1))
    frames = np.stack(pins,axis=1).astype('<f4')
    info['tackPins'] = base64.b64encode(frames.tobytes()).decode('ascii')
    return np.concatenate((verts,np.array(added,dtype=verts.dtype))), np.concatenate((indices,polygons))
