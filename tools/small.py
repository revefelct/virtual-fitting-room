exec(open('/home/claude/g/lib.py').read())
only=set(sys.argv[1:]);h=.0014;L=.285
fl=bpy.data.meshes.new('fl');fl.from_pydata([(-3,-3,0),(3,-3,0),(3,3,0),(-3,3,0)],[],[(0,1,2,3)]);floor=bpy.data.objects.new('fl',fl);sc.collection.objects.link(floor);floor.is_shadow_catcher=True
bd=None
from scipy.interpolate import PchipInterpolator as PI
_e=np.linspace(0,1,2001);_b=PI([0,.12,.25,.45,.68,.85,1],[.030,.031,.031,.030,.041,.040,.036])(_e)
_r=np.minimum(np.sqrt(np.clip(1-((.11-_e)/.11).clip(0)**2,0,1)),np.sqrt(np.clip(1-((_e-.78)/.22).clip(0)**2.2,0,1)))
def last(T):return np.interp(T,_e,_b*_r+.001)
def dome(X,Z,w,t,p=2.5):return ((np.abs(X/np.maximum(w,.003))**p+np.abs(np.maximum(Z,0)/t)**p+1e-9)**(1/p)-1)*np.maximum(np.minimum(w,t),.018)
def shoe(kind):
    g,o,_=grid(-.056,.056,-.31,.03,-.004,.26 if 'boot' in kind else .20,h);X,Y,Z=g;T=np.clip(-Y/L,-.1,1.1);w=last(np.clip(T,0,1));X=X-.006*np.sin(np.clip(T,0,1)*3)
    end=np.maximum(-T,T-1)*L;parts=[]
    if kind=='heel':
        zb=.092*(1-np.clip(T/.72,0,1)**1.5*(3-2*np.clip(T/.72,0,1))/1.0).clip(0,1);sole=np.maximum(np.maximum(np.abs(X)-w*.88,np.abs(Z-zb-.006)-.0042),end)
        st=lambda a,b,ht:np.maximum(np.abs(dome(X,Z-zb-.004,w*.95,ht))-.0016,np.abs(T-a)-b)
        arch=np.minimum(st(.72,.030,.040),st(.84,.022,.032));back=np.maximum(np.maximum(np.abs(np.sqrt((X/.031)**2+((Y+.036)/.036)**2)-1)*.031-.0016,np.maximum(.088-Z,Z-.136-.0*Y)),Y+.046)
        ring=np.sqrt((np.sqrt(X**2+((Y+.040)*.92)**2)-.034)**2+((Z-.136)*.30)**2)-.0028;spike=cone(X,Y,Z,(0,-.016,.094),(0,-.006,.0),.0125,.0042);spike=np.maximum(spike,-Z)
        d=np.minimum.reduce([sole,arch,back,ring,spike]);return [(d,o,'up')]
    tops=dict(loafer=[.080,.078,.066,.082,.062,.046,.036],boot=[.10,.11,.12,.105,.066,.052,.042],aboot=[.10,.11,.12,.10,.060,.046,.034])[kind];base=dict(loafer=.016,boot=.026,aboot=.022)[kind]
    zt=np.interp(T,_e,PI([0,.12,.32,.48,.68,.88,1],tops)(_e))-base+.004;up=np.maximum(dome(X,Z-base+.012,w,zt+.012,2.7),np.maximum(base-Z-.002,end*.9))
    if kind=='loafer':
        dm=dome(X,Z-base+.012,w,zt+.03+.012,2.7);tl=np.interp(T,_e,PI([0,.06,.2,.36,.47,.6,1],[.074,.070,.056,.056,.080,.12,.12])(_e))
        rear=np.maximum(np.maximum(np.maximum(dm,-(dm+.0075)),base-Z),np.maximum(Z-tl,-T*L));foot=np.maximum(np.maximum(dm+.002,base-Z),Z-base-.006);front=np.maximum(dome(X,Z-base+.012,w,zt+.012,2.7),np.maximum(base-Z,(.445-T+.35*(X/.04)**2*.06)*L));up=np.minimum.reduce([rear,foot,front]);s=np.maximum(np.abs(dome(X,Z-base+.012,w+.0012,zt+.0135,2.7))-.0016,np.abs(T-.53)-.045);up=np.minimum(up,np.maximum(s,-(Z-.03)))
    else:
        H=.215 if kind=='boot' else .175;sh=ell(X,Y+.052,.040,.050-.004*0)+(-.006)*np.clip((Z-.11)/.1,0,1);sh=np.maximum(sh,np.maximum(.03-Z,Z-H-.10*(Y+.05)*(kind=='aboot')));up=smin(up,sh,.022)
        inn=np.maximum(ell(X,Y+.052,.040,.050)+.0035-.006*np.clip((Z-.11)/.1,0,1),.09-Z);up=np.maximum(up,-inn)
        if kind=='aboot':up=np.minimum(up,1);
    up=gaussian_filter(np.maximum(up,np.maximum(end-.0005,-Y-.292)),1.5) if kind=='loafer' else up
    up=up-.0009*nz(X.shape,h,.012,.010,.012,5)*(T>.35)*(T<.75)
    sole=np.maximum(np.maximum(np.abs(X)-w-.0025,end-.002),np.maximum(-Z,Z-(base*.62)));hl=np.maximum(np.maximum(np.abs(X)-w-.001,-T*L-.002),np.maximum(T-.24,0)*L);hl=np.maximum(np.maximum(np.abs(X)-w-.001,(T-.25)*L),np.maximum(-Z,np.maximum(Z-base,-T*L-.002)))
    if kind!='loafer':sole=np.maximum(sole,-1);
    return [(up,o,'up'),(np.minimum(sole,hl),o,'sole')]
S={'10':('loafer','a','suede','#5f3f29','#2a1a10'),'11':('boot','a','leather','#1a1a1a','#0c0c0c'),'29':('heel','b','leather','#cfa88c',None),'30':('aboot','b','leather','#1b1a1a','#0c0c0c')}
(Xb,Yb,Zb),ob,hb=grid(-.40,.40,-.22,.17,0,1.88,.0042);BB={k:mesh(body(b,Xb,Yb,Zb),ob,hb,'b'+k) for k,b in(('a',M),('b',F))}
for b in BB.values():b.hide_render=True
def worn(n,k):
    floor.hide_render=True;view(0);b=BB[k];b.hide_render=False;b.is_holdout=True;shot('w-'+n);b.hide_render=True;floor.hide_render=False
for n,(kind,who,mt,hx,sx) in S.items():
    if only and n not in only:continue
    ms={'up':mat(mt,hx),'sole':mat('plain',sx or hx)};obs=[]
    for d,o,p in shoe(kind):
        q=mesh(d,o,h,'s');q.data.materials.append(ms[p]);obs.append(q);r=q.copy();sc.collection.objects.link(r);r.scale=(-1,1,1);obs.append(r)
    for i,q in enumerate(obs):q.location=((-.062 if i%2==0 else .062),(.0 if i%2==0 else .06),0);q.rotation_euler=(0,0,math.radians(-6 if i%2==0 else 3))
    H=.10 if kind=='loafer' else .11;view(0,(-1.7,-2.0,1.05),(0,-.11,H*.62),.42 if kind=='loafer' else .46,560,700);shot('p-'+n)
    b=M if who=='a' else F
    for i,q in enumerate(obs):q.location=((-1 if i%2==0 else 1)*(b['an'][0]+.008),.055,0);q.rotation_euler=(0,0,math.radians(-9 if i%2==0 else 9))
    worn(n,who)
    for q in obs:bpy.data.objects.remove(q)
    print(n,flush=True)
if not only or '31' in only:
    (X,Y,Z),o,hh=grid(-.19,.19,-.10,.10,-.01,.50,.0022);w=.150-.02*np.clip((Z-.05)/.2,0,1);wv=.0028*np.sin((X+Z)*235)*np.sin((X-Z)*235);q=np.stack([np.abs(X)-w+.02,np.abs(Y)-.055+.02+.10*np.clip(Z-.05,0,1)*.2,np.abs(Z-.115)-.115+.02]);d=np.linalg.norm(np.maximum(q,0),axis=0)+np.minimum(q.max(0),0)-.02-wv;d=np.maximum(d,-(np.maximum(d+.007,.03-Z)))
    han=np.minimum.reduce([np.sqrt((np.sqrt(X**2+((Z-.20)*.75)**2)-.085)**2+(Y-s*.030)**2)-.0062 for s in(-1,1)]);han=np.maximum(han,.19-Z);d=np.minimum(d,han)
    q=mesh(d,o,hh,'bag');q.data.materials.append(mat('leather','#93532a'));q.rotation_euler=(0,0,.35);view(0,(-1.5,-2.4,.85),(0,0,.165),.52,560,700);shot('p-31')
    q.rotation_euler=(0,0,.25);q.scale=(.86,)*3;q.location=(F['hd'][0]+.015,-.05,F['hd'][2]-.262);worn('31','b');bpy.data.objects.remove(q);print(31,flush=True)
if not only or '32' in only:
    (X,Y,Z),o,hh=grid(-.03,.03,-.03,.03,-.03,.03,.0006);d=np.sqrt((np.sqrt(X**2+Z**2)-.0215)**2+Y**2)-.0026;m=mat('gold','#c9a44f');q=mesh(d,o,hh,'h');q.data.materials.append(m);r=q.copy();sc.collection.objects.link(r)
    q.location=(-.022,0,.0245);r.location=(.030,.022,.0245);q.rotation_euler=(-.08,0,.5);r.rotation_euler=(-.12,0,-.35);view(0,(-.5,-2,.55),(.004,0,.026),.115,560,700);shot('p-32')
    for z,s in((q,-1),(r,1)):z.location=(s*.070,-.012,F['head'][2]-.052);z.rotation_euler=(0,0,s*.9);z.scale=(.95,)*3
    worn('32','b');print(32,flush=True);bpy.data.objects.remove(q);bpy.data.objects.remove(r)
if not only or '13' in only:
    (X,Y,Z),o,hh=grid(-.075,.075,-.075,.075,0,.05,.0012);th=np.arctan2(Y,X);r=np.sqrt(X**2+Y**2);d=np.maximum(np.minimum.reduce([np.abs(r-(.036+.0085*(k+th/(2*np.pi))))-.0021 for k in range(4)]),np.abs(Z-.0175)-.0165);q=mesh(d,o,hh,'belt');q.data.materials.append(mat('leather','#4c3422'))
    (X,Y,Z),o,hh=grid(-.03,.03,-.008,.008,-.028,.028,.0007);c=np.maximum(np.abs(X)-.024,np.abs(Z)-.021);d=np.maximum(np.maximum(c,-np.maximum(np.abs(X)-.019,np.abs(Z)-.016)),np.abs(Y)-.0022);b=mesh(d,o,hh,'bk');b.data.materials.append(mat('gold','#c4c6ca'));b.location=(-.010,-.071,.021);view(0,(-.5,-1.6,1.0),(0,0,.016),.20,560,700);shot('p-13');print(13)
