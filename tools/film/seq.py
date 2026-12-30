exec(open('/home/claude/r/rend.py').read())
import os;os.makedirs('/home/claude/r/s',exist_ok=True)
# neutral cloth, used as the swatch for clothes with no photo
gm=O['gown'].data.materials[0];gray,N,Lk,P=mat('gray');P.inputs['Base Color'].default_value=(.62,.62,.62,1);P.inputs['Roughness'].default_value=.6
O['gown'].data.materials[0]=gray;sc.view_settings.exposure=-1.1;[setattr(o,'hide_render',True) for o in HIS];look((-.5,-1.55,.75),(.02,0,.62),24*1.6/.42);shot('s/swatch',420,560,40);O['gown'].data.materials[0]=gm;sc.view_settings.exposure=-.35
for p in range(4):
    pose(p,0);shot(f's/K0{p}',900,1744,36);pose(p,1);shot(f's/K1{p}',1760,1045,36)
for i in range(28):
    pose(i/9,0);shot(f's/f0_{i:02d}',560,1085,16);pose(i/9,1);shot(f's/f1_{i:02d}',1120,665,16)
print('ALLDONE',flush=True)
