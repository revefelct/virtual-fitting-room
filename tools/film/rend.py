import bpy,math,sys,time
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='/home/claude/r/gown.blend')
sc=bpy.context.scene;O=bpy.data.objects
def mat(n):
    m=bpy.data.materials.new(n);m.use_nodes=True;return m,m.node_tree.nodes,m.node_tree.links,m.node_tree.nodes['Principled BSDF']
def bump(N,Lk,P,scale,strength,dist,kind='noise',stretch=None):
    tc=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');Lk.new(tc.outputs['Object'],mp.inputs[0])
    if stretch:mp.inputs['Scale'].default_value=stretch
    t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=6;Lk.new(mp.outputs[0],t.inputs[0])
    b=N.new('ShaderNodeBump');b.inputs['Strength'].default_value=strength;b.inputs['Distance'].default_value=dist;Lk.new(t.outputs[0],b.inputs['Height']);Lk.new(b.outputs[0],P.inputs['Normal']);return t
satin,N,Lk,P=mat('satin');P.inputs['Base Color'].default_value=(.034,.0013,.0045,1);P.inputs['Roughness'].default_value=.43;P.inputs['Specular IOR Level'].default_value=.7;P.inputs['Sheen Weight'].default_value=.12;P.inputs['Sheen Tint'].default_value=(.8,.15,.2,1);P.inputs['Sheen Roughness'].default_value=.4
P.inputs['Specular Tint'].default_value=(1,.45,.48,1);bump(N,Lk,P,900,.10,.0004)
linen,N,Lk,P=mat('linen');P.inputs['Base Color'].default_value=(.0075,.0072,.0075,1);P.inputs['Roughness'].default_value=.75;P.inputs['Sheen Weight'].default_value=.15;bump(N,Lk,P,700,.25,.0006)
stone,N,Lk,P=mat('stone');P.inputs['Base Color'].default_value=(.20,.195,.19,1);P.inputs['Roughness'].default_value=.55;bump(N,Lk,P,60,.12,.002)
wall,N,Lk,P=mat('wall');P.inputs['Base Color'].default_value=(.23,.222,.218,1);P.inputs['Roughness'].default_value=.9
t=bump(N,Lk,P,1.6,.15,.01);r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.175,.17,.168,1);r.color_ramp.elements[1].color=(.215,.209,.206,1);r.color_ramp.elements[0].position=.3;r.color_ramp.elements[1].position=.72;Lk.new(t.outputs[0],r.inputs[0]);Lk.new(r.outputs[0],P.inputs['Base Color'])
g=O['gown'];s=g.modifiers.new('t','SOLIDIFY');s.thickness=.002
for p in g.data.polygons:p.use_smooth=True
for n,m in(('gown',satin),('form',linen),('plinth',stone),('floor',wall)):O[n].data.materials.clear();O[n].data.materials.append(m)
s=O['form'].modifiers.new('s','SUBSURF');s.render_levels=1
# turned finial on the form's neck
bpy.ops.mesh.primitive_uv_sphere_add(radius=.020,location=(0,.004,1.59),segments=48,ring_count=24);k=bpy.context.object;bpy.ops.object.shade_smooth();brass,_,_,P=mat('metal');P.inputs['Metallic'].default_value=1;P.inputs['Roughness'].default_value=.25;P.inputs['Base Color'].default_value=(.5,.48,.46,1);k.data.materials.append(brass)
# seamless studio sweep
vs=[];pr=[(-12,0),(1.4,0)]+[(1.4+1.6*math.sin(x*math.pi/40),1.6-1.6*math.cos(x*math.pi/40)) for x in range(1,21)]+[(3.0,9)]
for y,z in pr:vs+=[(-16,y,z),(16,y,z)]
m=bpy.data.meshes.new('cyc');m.from_pydata(vs,[],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(pr)-1)]);cyc=bpy.data.objects.new('cyc',m);sc.collection.objects.link(cyc);m.materials.append(wall)
for p in m.polygons:p.use_smooth=True
bpy.data.objects.remove(O['floor'])
# his side: a midnight wool cape on a taller form
import os
if os.path.exists('/home/claude/r/his.blend'):
    with bpy.data.libraries.load('/home/claude/r/his.blend') as (src,dst):dst.objects=['gown','form','plinth']
    wool,N,Lk,P=mat('wool');P.inputs['Base Color'].default_value=(.0024,.0034,.0095,1);P.inputs['Roughness'].default_value=.8;P.inputs['Sheen Weight'].default_value=.16;P.inputs['Sheen Tint'].default_value=(.35,.45,.8,1);P.inputs['Sheen Roughness'].default_value=.35;bump(N,Lk,P,420,.35,.0009)
    for o,mm in zip(dst.objects,(wool,linen,stone)):
        sc.collection.objects.link(o);o.name='his_'+o.name.split('.')[0];o.location=Vector((-.80,.62,0))+(Vector((0,0,.035)) if 'plinth' in o.name else Vector());o.data.materials.clear();o.data.materials.append(mm)
        for p in o.data.polygons:p.use_smooth=len(p.vertices)<5
    k2=k.copy();sc.collection.objects.link(k2);k2.location=(-.80,.624,1.71)
sc.world=bpy.data.worlds.new('w');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.55,.6,.7,1);sc.world.node_tree.nodes['Background'].inputs[1].default_value=.035
def area(loc,target,size,size_y,power,spread=120,col=(1,.97,.94)):
    d=bpy.data.lights.new('a','AREA');d.shape='RECTANGLE';d.size=size;d.size_y=size_y;d.energy=power;d.spread=math.radians(spread);d.color=col;o=bpy.data.objects.new('a',d);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
area((-3.1,-1.7,2.7),(0,0,.95),.8,2.4,210,95)          # key: tall window-shaped softbox, left
area((-2.6,2.2,1.9),(.1,0,1),.35,2.2,45,80)              # edge, also from the left
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co
def look(loc,tgt,lens,f=None,shift=(0,0)):
    co.location=loc;co.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();cam.lens=lens;cam.shift_x,cam.shift_y=shift
    cam.dof.use_dof=bool(f)
    if f:cam.dof.focus_distance=(Vector(tgt)-Vector(loc)).length;cam.dof.aperture_fstop=f
sc.render.engine='CYCLES';cy=sc.cycles;cy.device='CPU';cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.use_adaptive_sampling=True;cy.adaptive_threshold=.03;cy.max_bounces=5
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - High Contrast';sc.view_settings.exposure=-.35;sc.render.use_persistent_data=True;sc.render.image_settings.file_format='PNG'
def shot(name,w,h,spp):
    sc.render.resolution_x=w;sc.render.resolution_y=h;cy.samples=spp;sc.render.filepath=f'/home/claude/r/{name}.png';t0=time.time();bpy.ops.render.render(write_still=True);print(name,round(time.time()-t0),flush=True)
cam.sensor_fit='VERTICAL';cam.sensor_height=24
HIS=[o for o in bpy.data.objects if o.name.startswith('his_')]+[k2]
# position, target, height of view at the target (m), f-stop
K=[((-.45,-6.0,1.25),(.04,0,1.36),3.05,0),((-.50,-1.55,1.36),(-.01,0,1.25),.92,3.2),((-1.75,-2.7,.62),(.03,0,.98),2.05,0),((-.25,-7.6,1.35),(-.36,.3,1.62),4.0,0)]
W=[((-.45,-6.0,1.15),(.04,0,.93),2.15,0),((-.50,-1.55,1.36),(-.01,0,1.18),.80,3.2),((-1.75,-2.7,.55),(.03,0,.82),1.75,0),((-.25,-7.6,1.25),(-.36,.3,.98),2.45,0)]
def pose(p,wide):
    T=W if wide else K;i=min(int(p),len(T)-2);t=p-i;t=t*t*(3-2*t);a,b=T[i],T[i+1]
    A,Bv=Vector(a[0])-Vector(a[1]),Vector(b[0])-Vector(b[1]);tg=Vector(a[1]).lerp(Vector(b[1]),t)
    d=A.length**(1-t)*Bv.length**t;dr=A.normalized().lerp(Bv.normalized(),t).normalized();view=a[2]**(1-t)*b[2]**t
    loc=tg+dr*d;f=24*d/view;blur=(1-t)*(i==1)+t*(i==0)
    look(loc,tg,f,(3.2+16*(1-blur)) if blur>.02 else None,(-.36 if wide else 0,0))
    s=max(0,min(1,(p-2.05)/.8));s=s*s*(3-2*s)
    for o in HIS:o.location.x=-.80-3.0*(1-s);o.hide_render=p<=2.05
