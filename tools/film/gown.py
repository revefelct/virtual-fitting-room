import bpy,math,sys,time
from mathutils import noise,Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def lerp(tab,z):
    for (a,*u),(b,*v) in zip(tab,tab[1:]):
        if a<=z<=b:
            t=(z-a)/(b-a);t=t*t*(3-2*t);return [x+(y-x)*t for x,y in zip(u,v)]
    return tab[0][1:] if z<tab[0][0] else tab[-1][1:]
# z, half width, half depth, forward offset
HIS=len(sys.argv)>1 and sys.argv[1]=='his'
B=[(.62,.150,.100,0),(.74,.168,.118,-.004),(.88,.172,.120,-.008),(1.00,.136,.097,0),(1.065,.116,.086,.003),(1.14,.127,.093,.006),(1.24,.145,.104,.006),(1.32,.153,.096,0),(1.375,.163,.080,-.006),(1.41,.150,.067,-.010),(1.435,.115,.059,-.012),(1.46,.074,.055,-.010),(1.49,.055,.053,-.006),(1.56,.051,.051,.004)]
if HIS:B=[(.62,.150,.105,0),(.80,.160,.112,0),(.95,.152,.108,0),(1.10,.152,.108,0),(1.28,.178,.122,0),(1.40,.200,.108,0),(1.47,.208,.088,-.006),(1.51,.180,.074,-.010),(1.54,.118,.066,-.012),(1.565,.076,.062,-.010),(1.60,.063,.061,-.004),(1.68,.060,.060,.004)]
def body(z,th,o=0):
    w,d,f=lerp(B,z);x=(w+o)*math.cos(th);y=(d+o)*math.sin(th)
    fr=max(0,-math.sin(th))
    for s in(() if HIS else(-1,1)):  # bust
        g=math.exp(-((z-1.235)/.052)**2-((x-s*.068)/.055)**2);y-=.034*g*fr
    return Vector((x,y-f*0+f,z))
def loft(name,fn,nz,nt,cap=False):
    vs=[fn(i/(nz-1),2*math.pi*j/nt) for i in range(nz) for j in range(nt)]
    fs=[(i*nt+j,i*nt+(j+1)%nt,(i+1)*nt+(j+1)%nt,(i+1)*nt+j) for i in range(nz-1) for j in range(nt)]
    if cap:fs+=[tuple(range((nz-1)*nt,nz*nt)),tuple(reversed(range(nt)))]
    m=bpy.data.meshes.new(name);m.from_pydata(vs,[],fs);m.update();o=bpy.data.objects.new(name,m);sc.collection.objects.link(o)
    for p in m.polygons:p.use_smooth=len(p.vertices)<5
    return o
form=loft('form',lambda u,t:body(.62+u*(1.06 if HIS else .94),t),90,96,True)
bpy.ops.mesh.primitive_plane_add(size=30);floor=bpy.context.object;floor.name='floor'
bpy.ops.mesh.primitive_cylinder_add(radius=.60,depth=.07,vertices=200,location=(0,0,.035));plinth=bpy.context.object;plinth.name='plinth'
b=plinth.modifiers.new('b','BEVEL');b.width=.006;b.segments=4;b.limit_method='ANGLE'
NT,NZ=300,170
if HIS:TOP,PA,PB,LEN=1.575,1.50,1.40,1.74
else:TOP,PA,PB,LEN=1.31,1.04,.93,1.62
HIP=1.47 if HIS else .90
def gown(u,t):
    s=u*LEN;fr=max(0,-math.sin(t))
    z=TOP-s if HIS else TOP+.018*math.exp(-((abs(math.cos(t))-.42)/.25)**2)*fr-.045*max(0,math.sin(t))-s
    if z>HIP:return body(z,t,.0045)
    q=HIP-z;p=body(HIP,t,.007);ang=.30 if HIS else .56
    e=min(1,q/.22);a=ang*e*(1 if HIS else 1+.30*math.cos(t-2.5));out=q*math.sin(a);down=q*math.cos(a)
    w=.022*min(1,q/.3)*math.sin((13 if HIS else 15)*t+4*noise.noise(Vector((math.cos(t),math.sin(t),0))))
    return Vector((p.x+(out+w)*math.cos(t),p.y+(out+w)*math.sin(t),HIP-down))
g=loft('gown',gown,NZ,NT)
vg=g.vertex_groups.new(name='pin')
for i in range(NZ):
    z=TOP-i/(NZ-1)*LEN;w=1 if z>PA else max(0,(z-PB)/(PA-PB))**1.5
    if w>0:vg.add(list(range(i*NT,(i+1)*NT)),w,'REPLACE')
c=g.modifiers.new('cloth','CLOTH');s=c.settings;s.quality=5;s.mass=.4 if HIS else .25;s.air_damping=1.4;s.tension_stiffness=22;s.compression_stiffness=22;s.shear_stiffness=6;s.bending_stiffness=1.6 if HIS else .35;s.vertex_group_mass='pin'
c.collision_settings.distance_min=.004;c.collision_settings.collision_quality=2;c.collision_settings.use_self_collision=False;c.collision_settings.self_distance_min=.0025
for o,t in((form,.004),(plinth,.004),(floor,.004)):
    m=o.modifiers.new('col','COLLISION');o.collision.thickness_outer=t;o.collision.cloth_friction=25;o.collision.damping=.6
sc.frame_end=60;c.point_cache.frame_end=60
t0=time.time()
for f in range(1,61):
    sc.frame_set(f)
    if f%5==0:print('sim',f,round(time.time()-t0),flush=True)
dg=bpy.context.evaluated_depsgraph_get();m=g.evaluated_get(dg).to_mesh()
import numpy as np
from scipy.ndimage import map_coordinates,gaussian_filter
V=np.empty(len(m.vertices)*3);m.vertices.foreach_get('co',V);V=V.reshape(NZ,NT,3)
V=np.stack([gaussian_filter(V[...,k],(.8,.8),mode=('nearest','wrap')) for k in range(3)],-1)
# refine the grid, then lay in the pleats along the cloth's own normal
UT,UZ=6,4;nt,nz=NT*UT,(NZ-1)*UZ+1
P=np.concatenate([V[:,-6:],V,V[:,:6]],1);jj,ii=np.meshgrid(np.arange(nt)/UT+6,np.arange(nz)/UZ)
X=np.stack([map_coordinates(P[...,k],[ii,jj],order=3,mode='nearest') for k in range(3)],-1)
du=np.roll(X,-1,1)-np.roll(X,1,1);dv=np.gradient(X,axis=0);n=np.cross(dv,du);n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9
if (n[5]*np.stack([np.cos(np.arange(nt)/nt*2*np.pi),np.sin(np.arange(nt)/nt*2*np.pi),0*np.arange(nt)],-1)).sum()<0:n=-n
z0=TOP-np.arange(nz)/(nz-1)*LEN;th=np.arange(nt)/nt*2*np.pi
rng=np.random.default_rng(4)
jit=sum(rng.normal()*np.cos(k*th+rng.uniform(0,6.3)) for k in range(3,30))*.0035
if HIS:
    N=0;D=np.zeros((nz,nt))
else:
    N=132;tw=np.clip((z0-1.055)/.25,0,1);tw=tw*0
    ph=N*(th[None,:]+jit[None,:]+tw[:,None]*np.cos(th)[None,:]*1.0)
    sh=np.abs(np.sin(ph/2))**.8
    amp=np.interp(z0[::-1],[-.4,0,.6,.95,1.05,1.15,1.31],[.0050,.0050,.0048,.0036,.0026,.0028,.0026])[::-1]
    amp=amp*np.clip((TOP-z0+.02)/.03,.3,1);var=1+.35*np.interp((th*7)%(2*np.pi),[0,3,6.28],[0,1,0])
    D=amp[:,None]*sh*var[None,:]
X=X+n*D[...,None]
X[...,2]=np.maximum(X[...,2],.004)
idx=np.arange(nz*nt).reshape(nz,nt);r=np.roll(idx,-1,1);F=np.stack([idx[:-1],r[:-1],r[1:],idx[1:]],-1).reshape(-1,4)
q=bpy.data.meshes.new('fine');q.vertices.add(len(X.reshape(-1,3)));q.vertices.foreach_set('co',X.ravel());q.loops.add(F.size);q.loops.foreach_set('vertex_index',F.ravel().astype(np.int32));q.polygons.add(len(F));q.polygons.foreach_set('loop_start',np.arange(0,F.size,4,dtype=np.int32));q.update(calc_edges=True);q.validate()
g.modifiers.clear();g.vertex_groups.clear();g.data=q
for o in(form,plinth,floor):o.modifiers.remove(o.modifiers['col'])
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/r/his.blend' if HIS else '/home/claude/r/gown.blend')
