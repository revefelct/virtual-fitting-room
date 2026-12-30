import bpy,math,time,sys,os
import numpy as np
from mathutils import Vector
from skimage import measure
from scipy.ndimage import gaussian_filter
from PIL import Image,ImageDraw,ImageFilter
OUT='/home/claude/g/o/';os.makedirs(OUT,exist_ok=True)
# canvas: x -.48..+.48, z -.02..1.90
def smin(a,b,k):
    h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def ell(x,y,w,d):
    k0=np.sqrt((x/w)**2+(y/d)**2);k1=np.sqrt((x/w**2)**2+(y/d**2)**2)+1e-6;return k0*(k0-1)/k1
def cone(X,Y,Z,a,b,ra,rb,fy=1):
    a=np.array(a);b=np.array(b);v=b-a;t=np.clip(((X-a[0])*v[0]+(Y-a[1])*v[1]+(Z-a[2])*v[2])/(v@v),0,1)
    return np.sqrt((X-a[0]-t*v[0])**2+((Y-a[1]-t*v[1])/fy)**2+(Z-a[2]-t*v[2])**2)-(ra+(rb-ra)*t)
def tube(X,Y,Z,tab,cy=0):
    t=np.array(tab);z=np.clip(Z,t[0,0],t[-1,0]);w=np.interp(z,t[:,0],t[:,1]);d=np.interp(z,t[:,0],t[:,2])
    e=ell(X,Y-cy,w,d);return np.maximum(e,np.maximum(t[0,0]-Z,Z-t[-1,0]))
def smooth(tab,n=60):
    from scipy.interpolate import PchipInterpolator as P
    t=np.array(tab,float);z=np.linspace(t[0,0],t[-1,0],n);return np.stack([z]+[P(t[:,0],t[:,k])(z) for k in range(1,t.shape[1])],1)
F=dict(sh=(.156,.0,1.385),el=(.232,.012,1.135),wr=(.280,-.02,.895),hd=(.296,-.035,.80),hip=(.088,0,.90),kn=(.088,-.006,.49),an=(.082,.012,.095),neck=1.47,head=(0,-.012,1.655),
 torso=smooth([(.79,.060,.050),(.825,.125,.090),(.865,.166,.110),(.90,.174,.116),(1.0,.152,.102),(1.09,.122,.086),(1.18,.134,.094),(1.27,.150,.104),(1.36,.146,.092),(1.41,.108,.070),(1.455,.062,.055),(1.50,.050,.050)]),r=(.043,.034,.024,.021,.084,.052,.033))
M=dict(sh=(.188,.0,1.440),el=(.262,.012,1.175),wr=(.308,-.02,.915),hd=(.322,-.035,.81),hip=(.092,0,.92),kn=(.094,-.006,.50),an=(.090,.012,.10),neck=1.535,head=(0,-.012,1.735),
 torso=smooth([(.81,.060,.055),(.845,.128,.095),(.885,.156,.110),(.94,.162,.115),(1.05,.150,.106),(1.14,.148,.104),(1.27,.172,.120),(1.38,.180,.116),(1.45,.132,.086),(1.505,.080,.068),(1.55,.062,.060)]),r=(.053,.042,.029,.025,.088,.058,.037))
def arms(b,X,Y,Z,o=(0,0,0),upto='wr'):
    A=np.abs(X);r=b['r'];d=smin(cone(A,Y,Z,b['sh'],b['el'],r[0]+o[0],r[1]+o[1]),cone(A,Y,Z,b['el'],b['wr'],r[1]+o[1],r[2]+o[2]),.018);tr=cone(A,Y,Z,(.030,.012,b['neck']-.012),(b['sh'][0]-.004,.006,b['sh'][2]+.004),.036+o[0]*.8,r[0]*.93+o[0]);return smin(d,tr,.03)
def legs(b,X,Y,Z,o=(0,0,0)):
    A=np.abs(X);r=b['r'];return smin(cone(A,Y,Z,b['hip'],b['kn'],r[4]+o[0],r[5]+o[1]),cone(A,Y,Z,b['kn'],b['an'],r[5]+o[1],r[6]+o[2]),.02)-.010*np.exp(-((Z-b['kn'][2]+.13)/.08)**2)*(o[0]==0)
def body(b,X,Y,Z):
    r=b['r'];A=np.abs(X);d=smin(tube(X,Y,Z,b['torso']),arms(b,X,Y,Z),.045);d=smin(d,cone(A,Y,Z,b['wr'],b['hd'],r[2],r[3],.7),.02);d=smin(d,legs(b,X,Y,Z),.04)
    d=smin(d,cone(A,Y,Z,(b['an'][0],.02,.05),(b['an'][0]+.018,-.14,.028),.038,.030),.03);h=b['head'];d=smin(d,cone(X,Y,Z,(0,.005,b['neck']-.03),(0,-.002,h[2]-.07),.050,.047),.03)
    s=np.sqrt((X/.072)**2+((Y-h[1])/.088)**2+((Z-h[2])/.112)**2);d=smin(d,(s-1)*.075,.025)
    if b is F:d=smin(d,np.sqrt((A-.068)**2+(Y+.066)**2+((Z-1.262)*.95)**2)-.050,.045)
    return d
def trunk(b,X,Y,Z,o=.010):
    d=tube(X,Y,Z,b['torso'])
    if b is F:d=smin(d,np.sqrt((np.abs(X)-.068)**2+(Y+.066)**2+((Z-1.262)*.95)**2)-.050,.045)
    return d-o
def grid(x0,x1,y0,y1,z0,z1,h):
    ax=[np.arange(a,b+h,h,dtype=np.float32) for a,b in((x0,x1),(y0,y1),(z0,z1))];return np.meshgrid(*ax,indexing='ij'),(x0,y0,z0),h
rng=np.random.default_rng(7)
def nz(shape,h,sx,sy,sz,seed=0):
    r=np.random.default_rng(seed).normal(size=tuple(s//3+1 for s in shape)).astype(np.float32);g=gaussian_filter(r,(sx/h/3,sy/h/3,sz/h/3));g/=g.std()+1e-9
    g=g.repeat(3,0).repeat(3,1).repeat(3,2)[:shape[0],:shape[1],:shape[2]];return gaussian_filter(g,1.3)
def wrk(shape,h,seed,sx=.03,sy=.05,sz=.05):
    'pulled creases: thin valleys between soft swells'
    n=nz(shape,h,sx,sy,sz,seed);return .8*n-.5*np.exp(-(n/.6)**2)
def mesh(d,org,h,name):
    v,f,_,_=measure.marching_cubes(np.pad(d,1,constant_values=1),0);v=(v-1)*h+np.array(org);m=bpy.data.meshes.new(name);m.vertices.add(len(v));m.vertices.foreach_set('co',v.astype(np.float32).ravel());f=f[:,::-1]
    m.loops.add(f.size);m.loops.foreach_set('vertex_index',f.ravel().astype(np.int32));m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype=np.int32));m.update(calc_edges=True);m.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    o=bpy.data.objects.new(name,m);sc.collection.objects.link(o);s=o.modifiers.new('s','SMOOTH');s.iterations=3;s.factor=.5;return o
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def lin(hx):
    c=[int(hx[i:i+2],16)/255 for i in(1,3,5)];return tuple(v/12.92 if v<=.04045 else((v+.055)/1.055)**2.4 for v in c)+(1,)
# seams, buttons and prints drawn flat, projected from the front
class Tex:
    def __init__(s):s.h=Image.new('L',(1920,3840),128);s.c=Image.new('RGBA',(1920,3840),(0,0,0,0));s.d=ImageDraw.Draw(s.h);s.p=ImageDraw.Draw(s.c)
    def P(s,pts,mir=0):return [((x*(-1 if mir else 1)+.48)*2000,(1.90-z)*2000) for x,z in pts]
    def line(s,pts,w=3,v=70,both=True):
        for m in((0,1) if both else(0,)):s.d.line(s.P(pts,m),fill=v,width=w,joint='curve')
    def poly(s,pts,v,both=True):
        for m in((0,1) if both else(0,)):s.d.polygon(s.P(pts,m),fill=v)
    def dot(s,x,z,r,v=255,col=None):
        X,Y=s.P([(x,z)])[0];R=r*2000;s.d.ellipse((X-R,Y-R,X+R,Y+R),fill=v)
        if col:s.p.ellipse((X-R,Y-R,X+R,Y+R),fill=col)
def mat(kind,hx,tex=None,b2=None):
    m=bpy.data.materials.new(kind);m.use_nodes=True;N,L=m.node_tree.nodes,m.node_tree.links;P=N['Principled BSDF'];I=P.inputs;base=lin(hx);tc=N.new('ShaderNodeTexCoord')
    K=dict(wool=(.85,.25,.3),twill=(.8,.15,.3),flannel=(.95,.4,.2),poplin=(.7,.1,.4),oxford=(.8,.1,.3),linen=(.85,.1,.3),denim=(.85,.1,.25),knit=(.95,.35,.2),rib=(.95,.35,.2),satin=(.52,.5,.32),silk=(.56,.45,.3),crepe=(.75,.2,.3),boucle=(1,.4,.2),suede=(1,.5,.15),leather=(.36,0,.55),gold=(.2,0,.5),plain=(.6,0,.4))[kind]
    I['Roughness'].default_value=K[0];I['Sheen Weight'].default_value=K[1]*.5;I['Specular IOR Level'].default_value=K[2]
    if kind=='gold':I['Metallic'].default_value=1
    def tx(scale,stretch=(1,1,1),kind2='noise',rot=0,det=4):
        mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=stretch;mp.inputs['Rotation'].default_value=(0,rot,0);L.new(tc.outputs['Object'],mp.inputs[0])
        t=N.new('ShaderNodeTexNoise' if kind2=='noise' else'ShaderNodeTexWave');t.inputs['Scale'].default_value=scale
        if kind2=='noise':t.inputs['Detail'].default_value=det
        L.new(mp.outputs[0],t.inputs[0]);return t
    prev=None
    def bump(t,s,d):
        nonlocal prev;b=N.new('ShaderNodeBump');b.inputs['Strength'].default_value=s;b.inputs['Distance'].default_value=d;L.new(t.outputs[0],b.inputs['Height'])
        if prev:L.new(prev.outputs[0],b.inputs['Normal'])
        prev=b
    if kind in('wool','flannel','poplin','oxford','crepe'):bump(tx(500),.25,.0006)
    if kind in('twill','denim'):bump(tx(330,kind2='wave',rot=.8),.35,.0007);bump(tx(300),.3,.0006)
    if kind=='linen':bump(tx(160,(1,1,9)),.5,.0008);bump(tx(160,(9,1,1)),.4,.0008)
    if kind=='knit':bump(tx(115,kind2='wave'),.55,.0014);bump(tx(420),.4,.0008)
    if kind=='rib':bump(tx(52,kind2='wave'),.9,.0032);bump(tx(420),.35,.0008)
    if kind=='boucle':bump(tx(120,det=8),1,.006);bump(tx(300),.8,.002)
    if kind=='suede':bump(tx(260),.5,.001)
    if kind=='leather':bump(tx(230),.22,.0008)
    if tex:
        import tempfile;n=OUT+f'_t{len(bpy.data.images)}.png';tex.h.filter(ImageFilter.GaussianBlur(1.6)).resize((960,1920),Image.LANCZOS).save(n)
        mp=N.new('ShaderNodeMapping');mp.inputs['Location'].default_value=(.5,.02/1.92,0);mp.inputs['Scale'].default_value=(1/.96,1/1.92,1);cb=N.new('ShaderNodeCombineXYZ');sp=N.new('ShaderNodeSeparateXYZ');L.new(tc.outputs['Object'],sp.inputs[0]);L.new(sp.outputs[0],cb.inputs[0]);L.new(sp.outputs[2],cb.inputs[1]);L.new(cb.outputs[0],mp.inputs[0])
        im=N.new('ShaderNodeTexImage');im.image=bpy.data.images.load(n);im.image.colorspace_settings.name='Non-Color';L.new(mp.outputs[0],im.inputs[0]);bump(im,1,.007)
        n2=n.replace('_t','_c');tex.c.resize((960,1920),Image.LANCZOS).save(n2);ic=N.new('ShaderNodeTexImage');ic.image=bpy.data.images.load(n2);L.new(mp.outputs[0],ic.inputs[0])
    if prev:L.new(prev.outputs[0],I['Normal'])
    col=N.new('ShaderNodeMixRGB');col.inputs[1].default_value=tuple(c*.78 for c in base[:3])+(1,);col.inputs[2].default_value=tuple(min(1,c*1.12) for c in base[:3])+(1,)
    v=tx(*{'denim':(9,),'boucle':(150,),'suede':(14,),'linen':(90,(1,1,8))}.get(kind,(12,)));rm=N.new('ShaderNodeMapRange');rm.inputs[1].default_value=.3;rm.inputs[2].default_value=.7
    if kind not in('denim','boucle','suede','linen'):rm.inputs[3].default_value=.5;rm.inputs[4].default_value=.75
    L.new(v.outputs[0],rm.inputs[0]);L.new(rm.outputs[0],col.inputs[0]);out=col
    if tex:
        mx=N.new('ShaderNodeMixRGB');L.new(ic.outputs[1],mx.inputs[0]);L.new(col.outputs[0],mx.inputs[1]);L.new(ic.outputs[0],mx.inputs[2]);out=mx
    L.new(out.outputs[0],I['Base Color']);return m
sc.world=bpy.data.worlds.new('w');sc.world.use_nodes=True;bg=sc.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.95,.97,1,1);bg.inputs[1].default_value=.24
def area(loc,tgt,sx,sy,p):
    d=bpy.data.lights.new('a','AREA');d.shape='RECTANGLE';d.size=sx;d.size_y=sy;d.energy=p;o=bpy.data.objects.new('a',d);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((-2.6,-2.6,2.3),(0,0,1),1.0,2.2,165);area((2.6,-2.0,1.4),(0,0,1),1,2,16)
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co
sc.render.engine='CYCLES';cy=sc.cycles;cy.device='CPU';cy.use_denoising=True;cy.samples=20;cy.max_bounces=4;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.05;sc.render.film_transparent=True;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.view_settings.view_transform='Standard'
def view(kind,loc=None,tgt=None,scale=1.92,w=640,h=1280):
    cam.type='ORTHO';cam.ortho_scale=scale;loc=loc or(0,-5,.94);tgt=tgt or(0,0,.94);co.location=loc;co.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();sc.render.resolution_x=w;sc.render.resolution_y=h
def shot(n):
    sc.render.filepath=OUT+n+'.png';bpy.ops.render.render(write_still=True)
