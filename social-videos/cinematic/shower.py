"""3D film: shower.py <shot> <seconds> <fps> <outdir> [--frames a,b] [--size WxH] [--spp n]. Set in metres, wall faces -Y."""
import bpy,sys,math,random,os
from mathutils import Vector
av=sys.argv;shot=av[1];SEC=float(av[2]);FPS=int(av[3]);OUT=av[4]
def opt(n,d):return av[av.index(n)+1] if n in av else d
RW,RH=map(int,opt('--size','720x1280').split('x'));SPP=int(opt('--spp','24'))
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;col=sc.collection
N=max(2,round(SEC*FPS));random.seed(4)
def mat(name,c=(.8,.8,.8),rough=.4,metal=0,emit=0,trans=0,ior=1.45,coat=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];I=b.inputs
    I['Base Color'].default_value=(*c,1);I['Roughness'].default_value=rough;I['Metallic'].default_value=metal;I['Transmission Weight'].default_value=trans;I['IOR'].default_value=ior;I['Coat Weight'].default_value=coat
    if emit:I['Emission Color'].default_value=(*c,1);I['Emission Strength'].default_value=emit
    return m
def ramp(nt,src,stops):
    r=nt.nodes.new('ShaderNodeValToRGB');e=r.color_ramp.elements
    while len(e)<len(stops):e.new(.5)
    for q,(p,c) in enumerate(stops):e[q].position=p;e[q].color=(*c,1)
    nt.links.new(src,r.inputs[0]);return r.outputs[0]
def noise(nt,vec,scale,det=6,dist=0,rough=.55):
    n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=det;n.inputs['Distortion'].default_value=dist;n.inputs['Roughness'].default_value=rough
    if vec:nt.links.new(vec,n.inputs['Vector'])
    return n.outputs[0]
def mth(nt,op,a,b=0):
    n=nt.nodes.new('ShaderNodeMath');n.operation=op
    for q,x in enumerate((a,b)):
        if isinstance(x,(int,float)):n.inputs[q].default_value=x
        else:nt.links.new(x,n.inputs[q])
    return n.outputs[0]
def marble():
    m=mat('marble',rough=.12,coat=.4);nt=m.node_tree;b=nt.nodes['Principled BSDF']
    g=nt.nodes.new('ShaderNodeNewGeometry');oi=nt.nodes.new('ShaderNodeObjectInfo');ad=nt.nodes.new('ShaderNodeVectorMath');ad.operation='ADD'
    sc_=nt.nodes.new('ShaderNodeVectorMath');sc_.operation='SCALE';sc_.inputs[3].default_value=17;cx=nt.nodes.new('ShaderNodeCombineXYZ')
    for q in range(3):nt.links.new(oi.outputs['Random'],cx.inputs[q])
    nt.links.new(cx.outputs[0],sc_.inputs[0]);tc=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(tc.outputs['Object'],ad.inputs[0]);nt.links.new(sc_.outputs[0],ad.inputs[1]);v=ad.outputs[0]
    n=noise(nt,v,1.25,10,.55,.62);vein=mth(nt,'ABSOLUTE',mth(nt,'SUBTRACT',n,.5))
    c1=ramp(nt,vein,[(0,(.5,.42,.24)),(.006,(.1,.15,.11)),(.03,(.014,.05,.038)),(.2,(.005,.022,.018))]);nt.links.new(c1,b.inputs['Base Color']);return m
BR=mat('brass',(.83,.56,.22),.2,1);BLK=mat('black',(.01,.012,.014),.35);GROUT=mat('grout',(.52,.5,.46),.9)
def cube(n,loc,dim,m,bev=0,par=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.scale=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=3
        for p in o.data.polygons:p.use_smooth=True
        o.modifiers.new('w','WEIGHTED_NORMAL')
    if m:o.data.materials.append(m)
    if par:o.parent=par
    return o
def cyl(a,b,r,m,v=48):
    a,b=Vector(a),Vector(b);d=b-a;bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d.length,vertices=v,location=(a+b)/2);o=bpy.context.object
    o.rotation_mode='QUATERNION';o.rotation_quaternion=d.to_track_quat('Z','Y');o.data.materials.append(m)
    for p in o.data.polygons:p.use_smooth=len(p.vertices)<5
    if r>.01:
        q=o.modifiers.new('b','BEVEL');q.width=min(.003,r*.2);q.segments=3
    return o
def area(loc,to,size,e,c=(1,1,1),sy=None):
    l=bpy.data.lights.new('a','AREA');l.size=size;l.energy=e;l.color=c
    if sy:l.shape='RECTANGLE';l.size_y=sy
    o=bpy.data.objects.new('a',l);col.objects.link(o);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;return o
cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);col.objects.link(cam);sc.camera=cam;cd.sensor_fit='VERTICAL';cd.sensor_height=24
def aim(p,t):cam.location=p;cam.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
def camkey(a,b,lens,fs=None,focus=None):
    cd.lens=lens
    for q in range(N):
        u=q/(N-1);u=u*.6+.4*u*u*(3-2*u);aim([x+(y-x)*u for x,y in zip(a[0],b[0])],[x+(y-x)*u for x,y in zip(a[1],b[1])]);cam.keyframe_insert('location',frame=q);cam.keyframe_insert('rotation_euler',frame=q)
    if fs:cd.dof.use_dof=True;cd.dof.aperture_fstop=fs;cd.dof.focus_distance=focus
def ease(u):u=min(max(u,0),1);return u*u*u*(u*(6*u-15)+10)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=(.02,.03,.045,1);bg.inputs[1].default_value=.6
def tiles(x0,x1,z0,z1,y,tw,th,m,gap=.004,skip=None,par=None,t=.01):
    nx=round((x1-x0)/tw);nz=round((z1-z0)/th);o=[]
    for i in range(nx):
        for k in range(nz):
            c=(x0+(i+.5)*tw,y,z0+(k+.5)*th)
            if skip and skip(c):continue
            o.append((cube('t',c,(tw-gap,t,th-gap),m,.0012,par),i,k))
    return o
def drop(x,y,z,s,m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=1,location=(x,y,z));o=bpy.context.object;o.scale=(s*.8,s*.5,s*1.1);o.data.materials.append(m)
    for p in o.data.polygons:p.use_smooth=True
    return o
if shot in('hero','macro','end'):
    M=marble();nx0,nx1,nz0,nz1=.6,1.2,1.2,1.5
    cube('g',(0,.02,1.35),(3.6,.02,2.7),GROUT)
    if shot!='macro':
        # back wall with a lit niche at x .3-.9, z 1.2-1.5
        inn=lambda c:abs(c[0]-.6)<.29 and 1.2<c[2]<1.5
        bpy.data.objects['g'].hide_render=True
        for d in((-1.05,1.35,1.5+.6,2.7),(1.35,1.35,.9,2.7),(.3,.6,1.2,1.2),(.3,2.1,1.2,1.2)):cube('g',(d[0]+(.3 if d[0]==.3 else 0),.02,d[1]),(d[2],.02,d[3]),GROUT)
        tiles(-1.8,1.8,0,2.7,.005,.6,.3,M,skip=lambda c:abs(c[0]-.6)<.29 and 1.2<c[2]<1.5) if 0 else tiles(-1.8+.3-.3,1.8,0,2.7,.005,.6,.3,M,skip=lambda c:abs(c[0]-.9)<.29 and 1.2<c[2]<1.5)
        for o in [o for o in bpy.data.objects if o.name.startswith('g')]:bpy.data.objects.remove(o)
        for x,z,a,b in((-.6,1.35,2.4,2.7),(1.5,1.35,.6,2.7),(.9,.6,.6,1.2),(.9,2.1,.6,1.2)):cube('gr',(x,.02,z),(a,.02,b),GROUT)
        cube('nb',(.9,.13,1.35),(.6,.02,.3),M);cube('nt',(.9,.07,1.505),(.6,.12,.01),M);cube('nf',(.9,.07,1.195),(.6,.12,.01),M);cube('nl',(.597,.07,1.35),(.01,.12,.3),M);cube('nr',(1.203,.07,1.35),(.01,.12,.3),M)
        cube('led',(.9,.115,1.494),(.56,.012,.006),mat('led',(1,.62,.28),emit=22));area((.9,.06,1.48),(.9,.06,1.2),.5,2.2,(1,.66,.34),.05)
        for x,h,r,m in((.78,.17,.03,mat('amb',(.5,.2,.04),.05,trans=.9)),(.9,.12,.034,mat('cer',(.75,.72,.66),.5)),(1.04,.2,.026,BLK)):cyl((x,.06,1.2),(x,.06,1.2+h),r,m)
        cube('left',(-1.81,-1.5,1.35),(.02,3,2.7),mat('plaster',(.09,.1,.1),.7));cube('floor',(0,-1.5,-.01),(3.6,3,.02),GROUT)
        for i in range(12):
            for j in range(10):cube('f',(-1.65+i*.3,-.15-j*.3,.004),(.297,.297,.01),M,.001)
        cube('ceil',(0,-1.5,2.71),(3.6,3,.02),mat('cl',(.12,.13,.13),.8));cube('cove',(0,-.04,2.695),(3.5,.05,.01),mat('cv',(1,.68,.38),emit=9))
        # rain head, valve, screen
        cyl((-.3,-.02,2.2),(-.3,-.5,2.2),.012,BR);cyl((-.3,-.5,2.2),(-.3,-.5,2.13),.012,BR);cyl((-.3,-.5,2.13),(-.3,-.5,2.115),.15,BR);cyl((-.3,0,2.2),(-.3,-.015,2.2),.035,BR)
        cube('v',(-.3,-.006,1.1),(.12,.012,.26),BR,.004)
        for z in(1.17,1.03):cyl((-.3,-.01,z),(-.3,-.06,z),.028,BR);cube('lv',(-.3,-.055,z+.02),(.01,.01,.07),BR,.002)
        G=mat('glass',(.93,.98,.96),0,trans=1,ior=1.45);cube('scr',(.42,-.62,1.05),(.01,1.1,2.1),G);cube('rail',(.42,-.62,2.105),(.022,1.1,.018),BR);cube('rail2',(.42,-.012,1.05),(.022,.02,2.1),BR)
        # water streaks
        W=mat('water',(.85,.93,1),.05,trans=.6,emit=.35);W.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.5
        for q in range(150):
            a,r=random.random()*6.283,.14*math.sqrt(random.random());x,y=-.3+r*math.cos(a),-.5+r*math.sin(a);L=random.uniform(.12,.4);o=cyl((x,y,-L/2),(x,y,L/2),.0011,W,6);ph=random.random()*2.1;ve=2.1/ (FPS*.75)
            for f in range(N):
                o.location.z=2.1-(ph+f*ve)%2.1;o.keyframe_insert('location',index=2,frame=f)
        area((-.3,-1.1,2.65),(-.3,0,.9),.4,26,(1,.86,.7));area((-1.6,-1.2,2.5),(0,0,1.0),.7,14,(.6,.78,1));area((1.6,-1.4,2.5),(.6,0,.9),.6,12,(1,.8,.6))
        for o in bpy.data.objects:
            if o.type=='LIGHT':o.visible_glossy=False
        if shot=='hero':camkey(((.45,-2.95,1.3),(.2,0,1.22)),((.1,-2.45,1.4),(.22,0,1.36)),19)
        else:camkey(((-.2,-2.5,1.42),(.2,0,1.36)),((.15,-2.9,1.35),(.2,0,1.28)),19)
    else:
        for o in list(bpy.data.objects):
            if o.name=='g':bpy.data.objects.remove(o)
        # grout darkens as water soaks in
        G2=mat('grout2',(.5,.48,.44),.85);nt=G2.node_tree;b=nt.nodes['Principled BSDF'];tc=nt.nodes.new('ShaderNodeNewGeometry');sx=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(tc.outputs['Position'],sx.inputs[0])
        lv=nt.nodes.new('ShaderNodeValue');n=noise(nt,tc.outputs['Position'],26);f=mth(nt,'SUBTRACT',mth(nt,'ADD',lv.outputs[0],mth(nt,'MULTIPLY',n,.22)),mth(nt,'SUBTRACT',1.42,sx.outputs[2]))
        cc=ramp(nt,f,[(0,(.58,.55,.5)),(.06,(.07,.06,.05))]);nt.links.new(cc,b.inputs['Base Color']);rr=ramp(nt,f,[(0,(.9,)*3),(.06,(.15,)*3)]);nt.links.new(rr,b.inputs['Roughness'])
        for q in range(N):lv.outputs[0].default_value=-.12+.42*q/(N-1);lv.outputs[0].keyframe_insert('default_value',frame=q)
        cube('gg',(0,.0085,1.3),(1.4,.012,1.0),G2);tiles(-.6,.6,.9,1.8,.005,.3,.3,M,gap=.007,t=.012)
        WD=mat('wd',(.8,.9,.9),.01,coat=1);WD.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.13
        for q in range(120):
            x,z=random.uniform(-.2,.2),random.uniform(1.0,1.45);drop(x,-.0015,z,random.choice((.0008,.0012,.0017,.0024)),WD)
        for q in range(16):
            x=random.uniform(-.13,.13);z=random.uniform(1.25,1.5);s=random.uniform(.0022,.0036);o=drop(x,-.002,z,s,WD);o.scale.z*=1.5;v=random.uniform(.02,.055)
            for f in range(0,N):
                t=f/FPS;o.location.z=z-v*t-.006*math.sin(t*3+q);o.location.x=x+.0025*math.sin(t*2.2+q*2);o.keyframe_insert('location',frame=f)
        area((-.5,-.35,1.6),(0,0,1.2),.25,3.4,(1,.8,.58));area((.5,-.5,1.0),(0,0,1.2),.4,1.6,(.6,.8,1));area((0,-.1,1.75),(0,0,1.2),.3,1.8,(1,.95,.9))
        camkey(((-.09,-.34,1.31),(.01,0,1.235)),((.07,-.3,1.17),(0,0,1.19)),50,4,.33)
if shot in('layers','damp','photo'):
    M=marble();root=bpy.data.objects.new('root',None);col.objects.link(root)
    cube('fl',(0,0,-.02),(12,12,.04),mat('fl',(.012,.016,.022),.22))
    # studs, insulation, board, membrane, adhesive, tiles
    S=[bpy.data.objects.new('L%d'%i,None) for i in range(5)]
    for o in S:col.objects.link(o);o.parent=root
    wood=mat('wood',(.5,.3,.14),.6);nt=wood.node_tree;tc=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(18,18,1.4);nt.links.new(tc.outputs['Object'],mp.inputs[0]);nt.links.new(ramp(nt,noise(nt,mp.outputs[0],2.5,5,.6),[(.3,(.36,.19,.08)),(.7,(.66,.43,.22))]),nt.nodes['Principled BSDF'].inputs['Base Color'])
    for x in(-.576,-.19,.19,.576):cube('s',(x,.06,.8),(.047,.095,1.6),wood,.002,S[0])
    for z in(.024,1.576):cube('s',(0,.06,z),(1.1,.095,.047),wood,.002,S[0])
    ins=mat('ins',(.75,.62,.3),1)
    for x in(-.383,0,.383):cube('i',(x,.07,.8),(.335,.07,1.5),ins,.01,S[0])
    bd=mat('board',(.42,.43,.42),.9);bnt=bd.node_tree;cube('b',(0,0,.8),(1.2,.0125,1.6),bd,.001,S[1])
    if shot=='damp':
        nt=bnt;g=nt.nodes.new('ShaderNodeTexCoord');lv=nt.nodes.new('ShaderNodeValue');vm=nt.nodes.new('ShaderNodeVectorMath');vm.operation='DISTANCE';nt.links.new(g.outputs['Object'],vm.inputs[0]);vm.inputs[1].default_value=(.2,0,-.1)
        n=noise(nt,g.outputs['Object'],3.2,9,.1,.62);f=mth(nt,'SUBTRACT',lv.outputs[0],mth(nt,'ADD',vm.outputs['Value'],mth(nt,'MULTIPLY',n,.6)))
        mould=noise(nt,g.outputs['Object'],38,5);wet=ramp(nt,f,[(0,(.42,.43,.42)),(.03,(.2,.15,.09)),(.09,(.14,.115,.08)),(.4,(.05,.05,.04))])
        nt.links.new(wet,nt.nodes['Principled BSDF'].inputs['Base Color']);nt.links.new(ramp(nt,f,[(0,(.9,)*3),(.05,(.3,)*3)]),nt.nodes['Principled BSDF'].inputs['Roughness'])
        for q in range(N):lv.outputs[0].default_value=.3+.72*ease(q/(N-1)*1.05);lv.outputs[0].keyframe_insert('default_value',frame=q)
    mem=mat('mem',(.01,.16,.42),.28,coat=.3);nt=mem.node_tree;tc=nt.nodes.new('ShaderNodeTexCoord');bp=nt.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.25;bp.inputs['Distance'].default_value=.004;nt.links.new(noise(nt,tc.outputs['Object'],55,4),bp.inputs['Height']);nt.links.new(bp.outputs[0],nt.nodes['Principled BSDF'].inputs['Normal'])
    if shot!='damp':cube('m',(0,-.012,.8),(1.2,.004,1.6),mem,.0008,S[2])
    ad=mat('adh',(.62,.61,.58),.95);nt=ad.node_tree;tc=nt.nodes.new('ShaderNodeTexCoord');wv=nt.nodes.new('ShaderNodeTexWave');wv.bands_direction='Z';wv.inputs['Scale'].default_value=32;wv.inputs['Distortion'].default_value=1.2;wv.inputs['Detail Scale'].default_value=.6;nt.links.new(tc.outputs['Object'],wv.inputs[0]);bp=nt.nodes.new('ShaderNodeBump');bp.inputs['Distance'].default_value=.006;bp.inputs['Strength'].default_value=1;nt.links.new(wv.outputs[1],bp.inputs['Height']);nt.links.new(bp.outputs[0],nt.nodes['Principled BSDF'].inputs['Normal'])
    T=[]
    if shot=='layers':
        cube('a',(0,-.018,.8),(1.2,.006,1.6),ad,0,S[3]);T=tiles(-.6,.6,0,1.6,-.028,.6,.4,M,par=S[4],t=.011)
        for q in range(N):
            t=q/FPS
            for o,d,t0 in((S[0],.42,.5),(S[1],.16,.45),(S[2],-.16,.4),(S[3],-.46,.3),(S[4],-.8,.15)):
                o.location.y=d*ease((t-t0)/1.9);o.keyframe_insert('location',index=1,frame=q)
        # the membrane glows softly once the layers are apart
        e=mem.node_tree.nodes['Principled BSDF'].inputs;e['Emission Color'].default_value=(.0,.12,.7,1)
        for q in range(N):e['Emission Strength'].default_value=.5*ease((q/FPS-2.6)/.9);e['Emission Strength'].keyframe_insert('default_value',frame=q)
        area((-2.4,-2.2,2.6),(0,0,.8),1.1,60,(1,.84,.66));area((2.6,-.8,2.2),(0,0,.8),1,45,(.55,.76,1));area((0,1.6,2.8),(0,0,.8),1.2,60,(1,.8,.6))
        camkey(((-1.5,-3.9,1.6),(0,-.1,.86)),((-3.45,-2.75,1.75),(0,-.3,.95)),29)
    if shot=='damp':
        # one column of tiles stays on; the bare board shows the damp behind
        T=tiles(-.6,.6,0,1.6,-.014,.6,.4,M,par=S[4],t=.011,skip=lambda c:c[0]>0 or c[2]>1.3)
        area((-1.7,-1.6,2.3),(0,0,.9),.7,48,(1,.82,.62));area((1.8,-1.2,1.5),(0,0,.8),.8,26,(.6,.8,1))
        camkey(((.55,-2.75,1.05),(.02,0,.86)),((.25,-2.0,1.0),(.06,0,.84)),28)
    if shot=='photo':
        ph=bpy.data.objects.new('ph',None);col.objects.link(ph)
        for d in((0,.1475,.146,.006),(0,-.1475,.146,.006),(-.07,0,.006,.3),(.07,0,.006,.3)):cube('p',(d[0],0,d[1]),(d[2],.009,d[3]),mat('ti',(.05,.05,.055),.25,.8),.002,ph)
        cube('btn',(.0745,0,.05),(.002,.004,.03),BR,0,ph);scn=mat('screen',(.9,.95,1),0,trans=1,ior=1.0);cube('sg',(0,0,0),(.134,.002,.289),scn,0,ph)
        UI=mat('ui',(1,1,1),emit=1.6);bar=mat('bar',(.005,.005,.006),.3)
        cube('b1',(0,-.002,-.118),(.134,.002,.054),bar,0,ph);cube('b2',(0,-.002,.132),(.134,.002,.024),bar,0,ph)
        for x in(-.0223,.0223):cube('gl',(x,-.002,.014),(.0006,.001,.21),UI,0,ph)
        for z in(-.021,.049):cube('gl',(0,-.002,z),(.134,.001,.0006),UI,0,ph)
        for rr_,m_ in((.0185,UI),(.0165,bar),(.0145,UI)):
            o=cyl((0,-.0035-(.0185-rr_)*.3,-.118),(0,-.0032-(.0185-rr_)*.3-.0004,-.118),rr_,m_);o.parent=ph
        for q in range(4):cube('ts',(-.38,-.22,.012+q*.0125),(.42,.3,.011),M,.001)
        bk=mat('bk',(.55,.55,.52),.5);cyl((.42,-.3,0),(.42,-.3,.26),.12,bk);cyl((.42,-.3,.255),(.42,-.3,.262),.112,mem)
        for q in range(N):
            u=ease(q/FPS/1.6);ph.location=(.0+.35*(1-u),-1.0,.9-.5*(1-u));ph.rotation_euler=(0,.5*(1-u)+.03*math.sin(q/FPS*1.4),.1*math.sin(q/FPS));ph.scale=(1.35,)*3;ph.keyframe_insert('location',frame=q);ph.keyframe_insert('rotation_euler',frame=q)
        cyl((.0,-.0,1.36),(.0,-.05,1.36),.016,BR);area((-1.6,-1.7,2.4),(0,0,.9),.7,55,(1,.84,.66));area((1.7,-1.5,1.6),(0,0,.8),.8,34,(.6,.8,1))
        camkey(((-.45,-2.9,1.15),(0,-.3,.82)),((.14,-2.5,1.0),(0,-.3,.85)),29)
if shot=='ceiling':
    cl=mat('cl',(.75,.73,.69),.9);nt=cl.node_tree;g=nt.nodes.new('ShaderNodeNewGeometry');lv=nt.nodes.new('ShaderNodeValue');vm=nt.nodes.new('ShaderNodeVectorMath');vm.operation='DISTANCE';nt.links.new(g.outputs['Position'],vm.inputs[0]);vm.inputs[1].default_value=(-.12,.25,2.6)
    n=noise(nt,g.outputs['Position'],2.6,7,.3);f=mth(nt,'SUBTRACT',lv.outputs[0],mth(nt,'ADD',vm.outputs['Value'],mth(nt,'MULTIPLY',n,.8)))
    nt.links.new(ramp(nt,f,[(0,(.75,.73,.69)),(.012,(.3,.17,.06)),(.05,(.5,.36,.19)),(.2,(.42,.3,.16)),(.24,(.24,.14,.06)),(.3,(.4,.29,.16))]),nt.nodes['Principled BSDF'].inputs['Base Color'])
    for q in range(N):lv.outputs[0].default_value=.34+.78*ease(q/(N-1));lv.outputs[0].keyframe_insert('default_value',frame=q)
    cube('c',(0,0,2.61),(6,6,.02),cl);wl=mat('wl',(.05,.085,.08),.7);cube('w',(0,2.2,1.3),(6,.02,2.6),wl);cube('w',(-2,0,1.3),(.02,6,2.6),wl)
    cor=mat('cor',(.72,.7,.66),.6);cube('co',(0,2.15,2.54),(6,.08,.12),cor,.03);cube('co',(-1.95,0,2.54),(.08,6,.12),cor,.03)
    cyl((.55,.7,2.6),(.55,.7,2.585),.06,BR);cyl((.55,.7,2.59),(.55,.7,2.12),.004,BLK)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=.13,location=(.55,.7,2.0));o=bpy.context.object;o.data.materials.append(mat('gl',(1,.78,.5),emit=5));[setattr(p,'use_smooth',True) for p in o.data.polygons];cyl((.55,.7,2.15),(.55,.7,2.11),.05,BR)
    WD=mat('wd',(.8,.9,.9),.01,coat=1);WD.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.13;o=drop(-.12,.25,2.597,.012,WD)
    for q in range(N):
        t=q/FPS;k=max(0,t-SEC*.62)%.9;o.location.z=2.597-4.9*k*k if t>SEC*.62 else 2.597;s=.012*ease(t/(SEC*.55)) if t<SEC*.62 else .012;o.scale=(s*.8,s*.8,s*1.1);o.keyframe_insert('location',frame=q);o.keyframe_insert('scale',frame=q)
    area((1.8,-1.6,.6),(0,.3,2.6),1.2,32,(.7,.83,1));area((-.6,-1.2,.4),(-.1,.3,2.6),1.4,16,(1,.85,.7))
    camkey(((.25,-1.45,1.15),(-.02,.5,2.36)),((.05,-1.0,1.3),(-.05,.42,2.42)),19)
if shot=='layers' and '--labels' in av:pass
r=sc.render;r.engine='CYCLES';c=sc.cycles;c.device='CPU';c.samples=SPP;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=7;c.transmission_bounces=6;c.diffuse_bounces=2;c.glossy_bounces=3;c.caustics_reflective=False;c.caustics_refractive=False;c.sample_clamp_indirect=4;c.use_adaptive_sampling=True;c.adaptive_threshold=.05
r.use_persistent_data=True;r.resolution_x=RW;r.resolution_y=RH;r.image_settings.file_format='JPEG';r.image_settings.quality=95;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=float(opt('--ev','0.1'));r.fps=FPS
if shot in('hero','end','photo'):r.use_motion_blur=False
import time
fr=[int(x) for x in opt('--frames','').split(',') if x] or range(N)
from bpy_extras.object_utils import world_to_camera_view as wv
import json
os.makedirs(OUT,exist_ok=True)
if shot=='layers':
    L=[]
    for q in range(N):
        sc.frame_set(q);L.append([list(wv(sc,cam,S[i].matrix_world@Vector(p)))[:2] for i,p in((4,(-.6,-.028,1.2)),(3,(-.6,-.018,.2)),(2,(.0,-.012,1.6)),(1,(.6,0,1.35)),(0,(.6,.06,.5)))])
    json.dump(L,open(OUT+'/labels.json','w'))
for q in fr:
    p=f'{OUT}/{shot}_{q:04d}.jpg'
    if os.path.exists(p) and '--frames' not in av:continue
    sc.frame_set(q);r.filepath=p;t=time.time();bpy.ops.render.render(write_still=True);print('F',shot,q,round(time.time()-t,1),flush=True)
