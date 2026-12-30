exec(open('/home/claude/g/lib.py').read())
only=set(sys.argv[1:]);T0=time.time()
B={}
for k,b in(('a',M),('b',F)):
    (X,Y,Z),o,h=grid(-.40,.40,-.22,.17,0,1.88,.0042);B[k]=mesh(body(b,X,Y,Z),o,h,'body'+k);B[k].data.materials.append(mat('plain','#4a4a4c'));B[k].hide_render=True
view(0)
def want(n):return not only or n in only
for k in'ab':
    if want('body'):B[k].hide_render=False;shot('body-'+k);B[k].hide_render=True
def make(n,who,parts,ghost=True):
    """parts: list of (sdf function, bounds, material)"""
    if not want(n):return
    obs=[]
    for fn,bd,m in parts:
        (X,Y,Z),o,h=grid(*bd,.0032);ob=mesh(fn(X,Y,Z,h),o,h,n);ob.data.materials.append(m);obs.append(ob)
    if ghost:shot('p-'+n)
    b=B[who];b.hide_render=False;b.is_holdout=True;shot('w-'+n);b.is_holdout=False;b.hide_render=True
    for ob in obs:bpy.data.objects.remove(ob)
    print(n,round(time.time()-T0),flush=True)
def shell(d,t=.0075):return np.maximum(d,-(d+t))
# --- torso garments
def top(b,tab,sleeve=(.016,.014,.012),hem=.8,neck=(.075,.05,.03),cuff=0,wr=.004,seed=1,raise_=None,cut=None,arm=True,k=.05,collar=None):
    nx,nf,nb=neck;tab=smooth(tab);N=b['neck']
    def f(X,Y,Z,h):
        d=smin(tube(X,Y,Z,tab),trunk(b,X,Y,Z),.02);A=np.abs(X)
        if arm:
            a=arms(b,X,Y,Z,sleeve);w=np.array(b['wr']);e=np.array(b['el']);u=(w-e)/np.linalg.norm(w-e);along=(A-w[0])*u[0]+(Y-w[1])*u[1]+(Z-w[2])*u[2];a=np.maximum(a,along-cuff);d=smin(d,a,k)
        w1=wrk(X.shape,h,seed,.026,.05,.075);w2=wrk(X.shape,h,seed+9,.026,.05,.018);d=d-wr*w1-wr*.45*w2*(np.exp(-((Z-b['el'][2])/.07)**2)*(A>.17)+.35)
        d=np.maximum(d,hem+.008*np.cos(X*9)-Z)
        if raise_:d=d-raise_(X,Y,Z)
        d=shell(d)
        nz_=np.where(Y<0,N-nf+ (A/nx)**2*nf*.92,N-nb+(A/nx)**2*nb*.9);d=np.maximum(d,np.where(A<nx,Z-nz_,Z-(N+.02)))
        if cut:d=np.maximum(d,cut(X,Y,Z))
        if collar:d=np.minimum(d,collar(X,Y,Z))
        return d
    return f
def poly(X,Z,pts):
    P=np.array(pts);ins=np.zeros(X.shape,bool);j=len(P)-1
    for i in range(len(P)):
        xi,zi=P[i];xj,zj=P[j];ins^=((zi>Z)!=(zj>Z))&(X<(xj-xi)*(Z-zi)/(zj-zi+1e-9)+xi);j=i
    return ins
def shirtcollar(b,r=.066):
    N=b['neck']
    def f(X,Y,Z):
        rad=np.sqrt(X**2+(Y*1.0-.002)**2);base=N-.022+.028*np.clip(Y/.07,-1,1);H=.040
        band=np.abs(rad-(r-(Z-base)*.12))-.0035;up=np.maximum(band,np.maximum(base-Z,Z-(base+H)))
        A=np.abs(X);leaf=poly(A,Z,[(.004,N-.030),(.018,N+.004),(.068,N+.022),(.074,N-.012),(.052,N-.072)])&(Y<0)
        surf=np.abs(Y+np.sqrt(np.maximum((r+.015)**2-X**2,0))-.0+.004*(N-Z)/.05+ .16*np.maximum(N-.02-Z,0))-.0035
        return np.minimum(up,np.where(leaf,surf,.02))
    return f
def shirt(b,tab,hx,kind,n,seed):
    N=b['neck'];t=Tex();z0=N-.05
    t.line([(0.016,z0),(.016,.8)],3,60,False);t.line([(-.016,z0),(-.016,.8)],3,60,False)
    for i in range(7):t.dot(0,z0-.035-i*.088,.0052,235,(int(hx[1:3],16)*9//10,int(hx[3:5],16)*9//10,int(hx[5:7],16)*9//10,255))
    s=b['sh'][0];t.line([(s-.012,N-.06),(s-.020,N-.13),(s-.012,N-.21)],3,60);t.line([(.06,1.33),(.135,1.33)],3,60,False);t.line([(.06,1.33),(.06,1.235),(.0975,1.222),(.135,1.235),(.135,1.33)],3,60,False)
    t.line([(.004,N-.030),(.018,N+.004)],5,40);t.line([(.074,N-.012),(.052,N-.072),(.004,N-.030)],7,30)
    w=b['wr'];t.line([(w[0]-.045,w[2]+.075),(w[0]+.035,w[2]+.05)],3,60)
    make(n,'a' if b is M else'b',[(top(b,tab,sleeve=(.014,.015,.014),hem=.80,neck=(.070,.036,.012),cuff=.022,wr=.0048,seed=seed,collar=shirtcollar(b,.073 if b is M else .064)),(-.40,.40,-.21,.19,.76,1.62),mat(kind,hx,t))])
MT=[(.78,.186,.128),(.93,.184,.130),(1.08,.176,.128),(1.27,.194,.140),(1.38,.196,.130),(1.45,.146,.094),(1.51,.092,.078),(1.56,.078,.074)]
shirt(M,MT,'#f6f6f4','poplin','4',3);shirt(M,MT,'#b4cbe6','oxford','5',14)
# crewneck, turtleneck
t=Tex();[t.line([(M['sh'][0]-.010,1.49),(M['sh'][0]-.022,1.40),(M['sh'][0]-.012,1.30)],4,60)]
rb=lambda b,hem:(lambda X,Y,Z:.0035*((Z<hem+.055)).astype(np.float32))
for i in range(60):t.line([(i*.0075,.86),(i*.0075,.915)],3,70)
def ring(b,r,z,th=.009,tilt=.030):return lambda X,Y,Z:np.sqrt((np.sqrt(X**2+(Y/1.0)**2)-r)**2+(Z-(z+tilt*np.clip(Y/r,-1,1)))**2*.35)-th
make('6','a',[(top(M,[(.85,.180,.124)]+[(z,w+.004,d+.004) for z,w,d in MT[1:]],sleeve=(.014,.015,.012),hem=.86,neck=(.083,.050,.012),cuff=.012,wr=.0052,seed=5,raise_=rb(M,.86),collar=ring(M,.083,1.512)),(-.40,.40,-.21,.19,.82,1.62),mat('knit','#3a3c40',t))])
FT=[(.80,.178,.122),(.90,.190,.130),(1.0,.170,.118),(1.09,.146,.108),(1.18,.148,.114),(1.265,.163,.134),(1.36,.158,.108),(1.415,.116,.080),(1.46,.074,.066),(1.50,.062,.060)]
def turt(X,Y,Z):
    rad=np.sqrt(X**2+Y**2);r=.060+.004*np.sin((Z-1.44)*95);return np.maximum(np.abs(rad-r)-.0055,np.maximum(1.445-Z,Z-1.535))
t=Tex();t.line([(F['sh'][0]-.010,1.43),(F['sh'][0]-.024,1.35),(F['sh'][0]-.014,1.26)],4,60)
make('25','b',[(top(F,FT,sleeve=(.012,.011,.009),hem=.86,neck=(.070,.02,.01),cuff=.014,wr=.0036,seed=6,raise_=rb(F,.85),collar=turt),(-.36,.36,-.20,.18,.80,1.56),mat('rib','#ba8d58',t))])
# camisole
def camicut(X,Y,Z):
    A=np.abs(X);line=1.335-.030*np.exp(-(X/.045)**2)+.018*np.exp(-((A-.095)/.03)**2);return np.where(Y<0,Z-line,Z-1.25)
def straps(X,Y,Z):
    A=np.abs(X);surf=np.abs(tube(X,Y,Z,smooth(FT))-0)-.003;c=np.abs(A-(.098-.05*(Z-1.35)))-.0045;return np.maximum(np.maximum(surf,c),np.maximum(1.30-Z,Z-1.47))
FC=[(.84,.196,.140)]+[(z,w+.006,d+.008) for z,w,d in FT[1:6]]+FT[6:]
make('24','b',[(top(F,FC,arm=False,hem=.86,neck=(.2,.0,.0),wr=.0060,seed=8,cut=camicut,collar=straps),(-.24,.24,-.20,.18,.82,1.49),mat('silk','#1b1b1c'))])
# --- jackets
def jacket(b,tab,hx,kind,n,button=1.15,hem=.785,seed=11,lap=.052,mode='lapel',extra=None,ghost=True,sl=(.018,.020,.020)):
    N=b['neck'];s=b['sh'][0];nx=.080 if b is M else .072;top_=N-.012
    vx=lambda Z:np.clip((Z-button)/(top_-button),0,1)*nx
    pts=[(.0,button-.01),(nx,top_),(nx+.012,top_+.004),(nx+lap*.75,top_-.052),(nx+lap*.32,top_-.066),(nx+lap*1.02,top_-.082),(nx+lap*.88,top_-.125),(.012,button+.01)]
    def cut(X,Y,Z):
        A=np.abs(X)
        if mode=='edge':g=.020+.05*np.clip((Z-1.33)/.12,0,1);return np.where(Y<0,g-A,-1)
        o=np.where(Z>button,vx(Z)-A,np.where(Z<button-.10,((np.clip(button-.10-Z,0,1))**1.6*1.05)-A,-.01));return np.where(Y<0.0,o,-1)
    def rz(X,Y,Z):
        A=np.abs(X);r=np.zeros_like(X)
        if mode=='lapel':r+=.0052*(poly(A,Z,pts)&(Y<0))
        r+=.0022*((X>-.004)&(X<.02)&(Y<0)&(Z<button)&(mode=='lapel'));pw=(A>.062)&(A<.150)&(Z>hem+.145)&(Z<hem+.200)&(Y<0);return r+(.0036*pw if mode!='edge' else 0)
    def col(X,Y,Z):
        rad=np.sqrt(X**2+(Y-.004)**2);z=N-.020+.032*np.clip(Y/.07,-1,1);c=np.maximum(np.abs(rad-(.081 if b is M else .072))-.0055,np.maximum(z-Z,Z-(z+.034)));return np.maximum(c,np.where(Y<-.02,.02,-1))
    t=Tex();A=[(nx+lap*.75,top_-.052),(nx+lap*.32,top_-.066),(nx+lap*1.02,top_-.082),(nx+lap*.88,top_-.125),(.012,button+.01)]
    if mode=='lapel':
        t.line(A,4,40);t.line([(nx+lap*.32,top_-.066),(nx*.82,top_-.050)],3,60);t.line([(.018,button-.0),(.022,button-.10),(.05,hem)],3,60,False)
        for z in(button,button-.095):t.dot(.004,z,.0085,245,(20,20,24,255) if n!='2' else(70,45,28,255));t.dot(.004,z,.004,110)
        t.line([(.062,hem+.205),(.150,hem+.198),(.150,hem+.148),(.062,hem+.152),(.062,hem+.205)],3,50);t.line([(.070,1.365),(.140,1.378),(.140,1.355),(.070,1.342),(.070,1.365)],3,50,False)
    t.line([(s+.012,N-.045),(s-.014,N-.11),(s-.022,N-.19)],4,50);t.line([(.105,N-.21),(.112,1.1),(.118,hem)],2,95)
    if extra:extra(t)
    P=[(top(b,tab,sleeve=sl,hem=hem,neck=(nx+.004,.0,.012),cuff=.012,wr=.0036 if mode!='edge' else .0025,seed=seed,raise_=rz,cut=cut,collar=col,k=.055),(-.42,.42,-.23,.21,hem-.03,N+.06),mat(kind,hx,t))]
    if n:make(n,'a' if b is M else'b',P,ghost)
    return P
MJ=[(.74,.208,.150),(.93,.198,.148),(1.12,.176,.138),(1.27,.202,.152),(1.38,.206,.140),(1.45,.160,.104),(1.525,.098,.084),(1.57,.085,.080)]
# --- trousers
def pants(b,hx,kind,rk,rh,rise=1.04,wt=None,crease=True,seed=20,jean=False,hem=.055,wr=.004,pleat=False,vol=.018):
    hp=b['torso']
    def f(X,Y,Z,h):
        A=np.abs(X);tr=np.array(hp);tab=smooth([(.79,.06,.05),(.82,.130,.095),(.86,.168 if b is M else .178,.118),(.92,np.interp(.92,tr[:,0],tr[:,1])+vol,.124),(rise,np.interp(rise,tr[:,0],tr[:,1])+.010,np.interp(rise,tr[:,0],tr[:,2])+.010)])
        kn=b['kn'];hipx=.093;L=smin(cone(A,Y,Z,(hipx,.002,.86),(kn[0]+.004,0,kn[2]),.098,rk),cone(A,Y,Z,(kn[0]+.004,0,kn[2]),(kn[0]+(.012 if rh<.1 else .034),.008,-.02),rk,rh),.012)
        if crease:L=L-.007*np.exp(-((A-kn[0]-.006)/.010)**2)*(Y<0)*(Z<.9)
        d=smin(smin(tube(X,Y,Z,tab),L,.03),np.maximum(trunk(b,X,Y,Z,.008),.86-Z),.02);w=wrk(X.shape,h,seed,.024,.05,.12);w2=wrk(X.shape,h,seed+3,.030,.05,.014)
        d=d-wr*w-wr*.8*w2*(np.exp(-((Z-kn[2])/.07)**2)+.9*np.exp(-((Z-hem-.05)/.06)**2)+.6*np.exp(-((Z-.84)/.05)**2))
        d=d-.0028*(Z>rise-.04);d=np.maximum(d,np.maximum(hem-Z,Z-rise-.006*np.clip(Y/.1,-1,1)));d=np.maximum(d,.003-A*(1-0*Z)-np.where(Z<.80,0,1)) ;return shell(d)
    t=Tex();t.line([(0,rise),(0,.82)],3,60,False);t.line([(-.3,rise-.04),(.3,rise-.04)],4,50,False)
    if jean:
        t.line([(.0,.87),(.03,.885),(.036,rise-.045)],3,60,False);t.line([(.070,rise-.042),(.085,rise-.085),(.165,rise-.105)],4,50);t.line([(.074,rise-.042),(.090,rise-.080),(.165,rise-.099)],2,90)
        for x in(.055,.13):t.line([(x,rise),(x,rise-.043)],14,175)
        t.dot(0,rise-.02,.009,255,(176,140,90,255));t.line([(.006,.80),(.012,.3),(.018,.05)],2,80)
        t.p.polygon(t.P([(.05,.80),(.13,.80),(.12,.42),(.06,.42)]),fill=(190,205,225,20));t.p.polygon(t.P([(.05,.80),(.13,.80),(.12,.42),(.06,.42)],1),fill=(190,205,225,20));t.c=t.c.filter(ImageFilter.GaussianBlur(60))
        t.p=ImageDraw.Draw(t.c);t.dot(0,rise-.02,.009,255,(176,140,90,255))
    else:
        t.line([(.105,rise-.04),(.150,rise-.19)],4,50);t.dot(0,rise-.02,.006,220)
        if pleat:t.line([(.060,rise-.04),(.066,rise-.17)],5,45);t.line([(.085,rise-.04),(.088,rise-.13)],4,60)
    return (f,(-.30,.30,-.20,.20,.0,rise+.03),mat(kind,hx,t))
make('7','a',[pants(M,'#cbbd9f','twill',.086,.080,pleat=True,vol=.024,seed=21)])
make('8','a',[pants(M,'#77797d','flannel',.082,.077,seed=24)])
make('9','a',[pants(M,'#202a40','denim',.074,.066,rise=1.02,crease=False,jean=True,seed=27,wr=.005,vol=.012)])
make('26','b',[pants(F,'#1c1c1f','crepe',.105,.142,rise=1.10,seed=30,hem=.03,vol=.012)])
make('27','b',[pants(F,'#8fa9c6','denim',.074,.074,rise=1.08,crease=False,jean=True,seed=33,wr=.0045,vol=.008,hem=.08)])
suit=jacket(M,MJ,'#1b2238','wool',None,seed=12)
make('1','a',[pants(M,'#1b2238','wool',.080,.075,seed=22)]+suit)
jacket(M,MJ,'#8a5f38','linen','2',seed=15)
def truck(t):
    t.line([(.0,1.47),(.0,.90)],4,45,False);[t.dot(.0,z,.0085,250,(120,112,100,255)) for z in(1.44,1.35,1.26,1.17,1.08,.99)]
    t.line([(.05,1.36),(.150,1.36),(.150,1.31),(.10,1.295),(.05,1.31),(.05,1.36)],4,45);t.line([(.03,1.385),(.19,1.385)],3,60);t.line([(.055,1.295),(.045,.93)],3,60);t.line([(.145,1.295),(.115,.93)],3,60);t.line([(0,.93),(.22,.93)],4,50)
if want('3'):
    MK=[(.87,.186,.132),(.96,.196,.140),(1.10,.196,.142),(1.27,.206,.150),(1.39,.204,.138),(1.455,.158,.100),(1.52,.098,.082),(1.57,.084,.080)];t=Tex();truck(t);t.line([(M['sh'][0]+.008,1.49),(M['sh'][0]-.016,1.42),(M['sh'][0]-.020,1.33)],4,50)
    make('3','a',[(top(M,MK,sleeve=(.017,.019,.016),hem=.885,neck=(.080,.055,.012),cuff=.008,wr=.0050,seed=17,raise_=rb(M,.875),collar=shirtcollar(M,.080)),(-.42,.42,-.22,.20,.85,1.62),mat('suede','#2b2826',t))])
FJ=[(.90,.196,.140),(1.0,.186,.134),(1.09,.170,.130),(1.18,.170,.136),(1.265,.182,.150),(1.36,.176,.128),(1.415,.134,.094),(1.475,.082,.074),(1.51,.070,.068)]
def bou(t):
    t.line([(.022,1.43),(.022,.93)],12,215);t.line([(.022,.945),(.22,.945)],12,215)
    for z in(1.24,1.03):t.line([(.062,z),(.128,z)],12,215);t.line([(.062,z),(.062,z-.055),(.128,z-.055),(.128,z)],4,60);t.dot(.095,z-.02,.006,255,(190,150,80,255));t.dot(-.095,z-.02,.006,255,(190,150,80,255))
jacket(F,FJ,'#efe8d8','boucle','23',hem=.925,seed=18,mode='edge',extra=bou,sl=(.016,.018,.022))
# --- skirts and dresses
def skirtpart(b,rise,hem,flare,folds,amp,seed,Xs=.0):
    def g(X,Y,Z,h):
        tk=np.maximum(np.maximum(trunk(b,X,Y,Z,.012),Z-rise),.80-Z);u=np.clip((.88-Z)/(.88-hem),0,1);tr=b['torso'];w=np.interp(np.clip(Z,.90,2),tr[:,0],tr[:,1])+.008+flare*u;d=np.interp(np.clip(Z,.90,2),tr[:,0],tr[:,2])+.010+flare*.75*u
        th=np.arctan2(Y/d,X/w);ph=folds*th+1.3*np.sin(2*th+seed)+.8*np.sin(3*th+2*seed);fo=(np.abs(np.sin(ph/2))**.8*2-1);fold=amp*u**.75*fo;return np.minimum(tk,np.maximum(ell(X,Y,w+fold,d+fold),np.maximum(hem+.01*np.cos(ph)-Z,Z-rise)))
    return g
sk=skirtpart(F,1.09,.36,.085,13,.013,1.0)
def f28(X,Y,Z,h):return shell(sk(X,Y,Z,h)-.0022*nz(X.shape,h,.02,.05,.08,41)-.003*(Z>1.06))
t=Tex();t.line([(-.3,1.06),(.3,1.06)],4,50,False)
make('28','b',[(f28,(-.36,.36,-.28,.28,.32,1.12),mat('satin','#62633d',t))])
def slip(X,Y,Z,h):
    d=smin(tube(X,Y,Z,smooth([(1.0,.166,.114),(1.09,.140,.104),(1.18,.146,.112),(1.265,.160,.132),(1.36,.168,.106),(1.425,.150,.080)])),skirtpart(F,1.06,.20,.075,10,.013,2.2)(X,Y,Z,h),.004);d=smin(d,np.maximum(trunk(F,X,Y,Z),.85-Z),.02)
    d=d-.0045*nz(X.shape,h,.016,.05,.05,44)-.003*np.maximum(0,np.sin((Z*1.0+X*1.1)*70))*np.exp(-((Z-1.09)/.09)**2);return np.minimum(np.maximum(shell(d),camicut(X,Y,Z)),straps(X,Y,Z))
make('21','b',[(slip,(-.34,.34,-.26,.26,.17,1.49),mat('satin','#64192c'))])
t=Tex();R=np.random.default_rng(3)
for i in range(44):
    for j in range(75):t.p.ellipse([(c+o) for c,o in zip([i*44+(j%2)*22,j*38+400]*2,(-7,-7,7,7))],fill=(242,240,234,255))
t.line([(.07,1.44),(-.075,1.12)],5,45,False);t.line([(.055,1.09),(.075,.42)],4,55,False);t.line([(-.2,1.125),(.2,1.125)],4,45,False);t.line([(-.2,1.085),(.2,1.085)],4,45,False)
def wrap(X,Y,Z,h):
    d=smin(tube(X,Y,Z,smooth([(1.0,.166,.114),(1.09,.142,.106),(1.18,.150,.116),(1.265,.165,.136),(1.36,.160,.108),(1.415,.118,.082),(1.475,.074,.066)])),skirtpart(F,1.06,.42,.105,12,.013,3.1)(X,Y,Z,h),.004);d=smin(d,np.maximum(trunk(F,X,Y,Z),.85-Z),.02)
    a=arms(F,X,Y,Z,(.016,.018,.02));e=F['el'];a=np.maximum(a,e[2]+.055-Z);d=smin(d,a,.045)-.0042*nz(X.shape,h,.018,.05,.05,47)-.0045*((Z>1.085)&(Z<1.125))
    v=np.where(Y<0,(Z-1.15)*.27-np.abs(X),np.abs(X)*-1+.0-1);v=np.where(Z>1.15,v,-1);return np.maximum(np.maximum(shell(d),v),np.where(np.abs(X)<.074,Z-1.462,Z-1.49))
make('22','b',[(wrap,(-.36,.36,-.28,.28,.39,1.50),mat('crepe','#212d50',t))])
# --- tie and belt, worn
def tie(X,Y,Z,h):
    A=np.abs(X);w=np.interp(Z,[1.045,1.10,1.30,1.468,1.470,1.492,1.505],[.0,.034,.027,.0125,.020,.016,.014]);sy=-(np.interp(Z,[1.0,1.15,1.27,1.38,1.46,1.50],[.140,.142,.150,.140,.100,.090]));return np.maximum(np.maximum(A-w,np.abs(Y-sy+.0)-.006+A*.10),np.maximum(1.045-Z,Z-1.505))
make('12','a',[(tie,(-.05,.05,-.18,-.05,1.02,1.52),mat('rib','#611b2d'))])
def belt(X,Y,Z,h):return np.maximum(np.abs(ell(X,Y,.172,.128))-.0045,np.abs(Z-1.017)-.016)
def buckle(X,Y,Z,h):q=np.maximum(np.abs(X)-.024,np.abs(Z-1.017)-.021);return np.maximum(np.maximum(q,-(np.maximum(np.abs(X)-.017,np.abs(Z-1.017)-.014))),np.abs(Y+.132)-.004)
make('13','a',[(belt,(-.2,.2,-.16,.16,.98,1.05),mat('leather','#4c3422')),(buckle,(-.04,.04,-.15,-.11,.98,1.05),mat('gold','#c4c6ca'))])
