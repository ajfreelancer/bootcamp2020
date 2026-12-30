"""3D cutaways for the roofing reels. roof3d.py <leak|jet|edge|fall> <seconds> <fps> <outdir> [--frames a,b] [--size WxH] [--spp n]. Metres. Uses the helpers and the render tail of ../cinematic/shower.py."""
import os,sys
P=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','cinematic','shower.py')).read()
exec(P.split("if shot in('hero','macro','end'):")[0])
TAIL="r=sc.render;r.engine='CYCLES'"+P.split("r=sc.render;r.engine='CYCLES'")[1].split("if shot=='layers':")[0]
def pic(name,scale,c0,c1,rough=.6,bump=.3,dist=.003,stretch=(1,1,1),per=0):
    """surface with a noise colour and a bump, different on every object"""
    m=mat(name,rough=rough);nt=m.node_tree;b=nt.nodes['Principled BSDF'];tc=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=stretch;nt.links.new(tc.outputs['Object'],mp.inputs[0])
    oi=nt.nodes.new('ShaderNodeObjectInfo');cx=nt.nodes.new('ShaderNodeCombineXYZ');k=mth(nt,'MULTIPLY',oi.outputs['Random'],40);[nt.links.new(k,cx.inputs[q]) for q in range(3)];nt.links.new(cx.outputs[0],mp.inputs['Location'])
    n=noise(nt,mp.outputs[0],scale,8,.3);c=ramp(nt,n,[(.3,c0),(.7,c1)])
    if per:
        h=nt.nodes.new('ShaderNodeHueSaturation');nt.links.new(c,h.inputs['Color']);nt.links.new(mth(nt,'ADD',1-per/2,mth(nt,'MULTIPLY',oi.outputs['Random'],per)),h.inputs['Value']);c=h.outputs[0]
    nt.links.new(c,b.inputs['Base Color']);bp=nt.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=dist;nt.links.new(n,bp.inputs['Height']);nt.links.new(bp.outputs[0],b.inputs['Normal']);return m
WOOD=pic('wood',3,(.33,.17,.07),(.62,.39,.19),.6,.25,.002,(12,1.2,12));PLY=pic('ply',5,(.5,.33,.17),(.68,.49,.28),.6,.1,.001,(1,6,1))
SLATE=pic('slate',7,(.05,.058,.068),(.12,.13,.145),.38,.5,.004,per=.5);CLAY=pic('clay',9,(.24,.085,.045),(.42,.17,.09),.75,.5,.003,per=.5)
FELT=pic('felt',30,(.015,.015,.017),(.035,.034,.035),.9,.4,.002);INS=pic('ins',14,(.62,.45,.14),(.8,.64,.27),1,1,.02);FOAM=pic('foam',20,(.7,.6,.36),(.8,.71,.46),.95,.2,.001);PLAS=mat('plas',(.7,.68,.64),.9)
RUB=pic('rub',60,(.012,.013,.015),(.028,.029,.032),.42,.12,.001);LEAD=pic('lead',6,(.24,.26,.28),(.42,.44,.46),.42,.25,.002);FL=mat('fl',(.012,.016,.022),.22)
def brick():
    m=mat('brick',rough=.85);nt=m.node_tree;b=nt.nodes['Principled BSDF'];g=nt.nodes.new('ShaderNodeNewGeometry');sx=nt.nodes.new('ShaderNodeSeparateXYZ');cx=nt.nodes.new('ShaderNodeCombineXYZ');nt.links.new(g.outputs['Position'],sx.inputs[0]);nt.links.new(mth(nt,'ADD',sx.outputs[0],sx.outputs[1]),cx.inputs[0]);nt.links.new(sx.outputs[2],cx.inputs[1])
    t=nt.nodes.new('ShaderNodeTexBrick');nt.links.new(cx.outputs[0],t.inputs[0]);I=t.inputs
    for k,v in(('Scale',1),('Brick Width',.225),('Row Height',.075),('Mortar Size',.0055),('Mortar Smooth',.15),('Bias',-.1)):I[k].default_value=v
    I['Color1'].default_value=(.42,.29,.15,1);I['Color2'].default_value=(.27,.16,.085,1);I['Mortar'].default_value=(.5,.47,.41,1)
    n=noise(nt,g.outputs['Position'],35,6);mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=.6;nt.links.new(t.outputs[0],mx.inputs[6]);nt.links.new(ramp(nt,n,[(.3,(.55,)*3),(.7,(1.15,)*3)]),mx.inputs[7]);nt.links.new(mx.outputs[2],b.inputs['Base Color'])
    bp=nt.nodes.new('ShaderNodeBump');bp.inputs['Distance'].default_value=.006;bp.inputs['Strength'].default_value=.8;nt.links.new(mth(nt,'SUBTRACT',mth(nt,'MULTIPLY',n,.35),t.outputs[1]),bp.inputs['Height']);nt.links.new(bp.outputs[0],b.inputs['Normal']);return m
WAT=mat('wat',(.35,.68,1),.03,emit=.55,coat=1);SHEET=mat('sheet',(.3,.6,.9),.02,trans=.75,emit=.08,ior=1.33,coat=1)
LAB=[]
def emp(n,par=None):
    o=bpy.data.objects.new(n,None);col.objects.link(o);o.parent=par;return o
def ball(r,m,par=None,seg=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,radius=r);o=bpy.context.object;o.data.materials.append(m);o.parent=par
    for p in o.data.polygons:p.use_smooth=True
    return o
def follow(path,n,speed,r,m,t0=0,par=None,jit=.004,stretch=2.2):
    """a stream of drops that run along a line of points and start one after the other"""
    P_=[Vector(p) for p in path];L=[(b-a).length for a,b in zip(P_,P_[1:])];T_=sum(L)
    for q in range(n):
        s=r*random.uniform(.6,1.15);o=ball(s,m,par);dx=Vector((random.uniform(-jit,jit),random.uniform(-jit,jit),random.uniform(-jit,jit)*.3));o.rotation_mode='QUATERNION'
        for f in range(N):
            d=(f/FPS-t0-q*T_/speed/n)*speed;vis=d>0;d=d%T_ if vis else 0;k=0
            while k<len(L)-1 and d>L[k]:d-=L[k];k+=1
            dr=(P_[k+1]-P_[k]).normalized();o.location=P_[k]+dr*d+dx;o.rotation_quaternion=dr.to_track_quat('Z','Y');o.scale=(1,1,stretch) if vis else (0,0,0)
            o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_quaternion',frame=f);o.keyframe_insert('scale',frame=f)
    for a in bpy.data.actions:
        for fc in getattr(a,'fcurves',[]):
            for kp in fc.keyframe_points:kp.interpolation='CONSTANT'
def trickle(path,r,t0,t1,m,par=None):
    """a thin run of water that grows along a line of points"""
    c=bpy.data.curves.new('tr','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=4;c.use_fill_caps=True;sp=c.splines.new('NURBS');pts=[]
    P_=[Vector(p) for p in path]
    for a,b in zip(P_,P_[1:]):
        k=max(2,int((b-a).length/.035));pts+=[a.lerp(b,q/k)+(Vector((0,random.uniform(-.004,.004),random.uniform(-.005,.005))) if q else Vector()) for q in range(k)]
    pts.append(P_[-1]);sp.points.add(len(pts)-1)
    for q,v in enumerate(pts):sp.points[q].co=(*v,1);sp.points[q].radius=random.uniform(.6,1.25)
    sp.use_endpoint_u=True;sp.order_u=3;o=bpy.data.objects.new('tr',c);col.objects.link(o);o.parent=par;c.materials.append(m)
    for f in range(N):
        c.bevel_factor_end=min(max((f/FPS-t0)/(t1-t0),0),1);c.keyframe_insert('bevel_factor_end',frame=f);o.hide_render=f/FPS<=t0;o.keyframe_insert('hide_render',frame=f)
def rain(n,x,y,z,v=6,ln=.12):
    for q in range(n):
        px,py=random.uniform(*x),random.uniform(*y);zl=max(z[0],.16+(py+.95)*math.tan(math.radians(40))+.16) if py>-.98 else z[0];o=cyl((px,py,-ln/2),(px,py,ln/2),.0014,SHEETR,6);o.parent=None;ph=random.random()*(z[1]-zl)
        for f in range(N):o.location.z=z[1]-(ph+f/FPS*v)%(z[1]-zl);o.keyframe_insert('location',index=2,frame=f)
SHEETR=mat('rainm',(.7,.85,1),.1,emit=.5);SHEETR.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.45
def path_cam(K,lens,fs=None):
    """K: (time, position, target) keys, joined smoothly"""
    cd.lens=lens
    for f in range(N):
        t=f/FPS;k=max(q for q in range(len(K)-1) if K[q][0]<=t+1e-6) if t>=K[0][0] else 0;a,b=K[k],K[k+1];u=min((t-a[0])/(b[0]-a[0]),1);u=u*u*(3-2*u);p=[x+(y-x)*u for x,y in zip(a[1],b[1])];g=[x+(y-x)*u for x,y in zip(a[2],b[2])];aim(p,g);cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
        if fs:cd.dof.use_dof=True;cd.dof.aperture_fstop=fs;cd.dof.focus_distance=(Vector(p)-Vector(g)).length;cd.dof.keyframe_insert('focus_distance',frame=f)
if shot in('leak','jet'):
    # slope: local y runs up the roof, z is outwards. It rests on a ceiling joist at the eaves.
    A=math.radians(40);R=emp('R');R.rotation_euler=(A,0,0);R.location=(0,-.95,.16);LEN=2.3
    def W3(y,z,x=0):return (x,-.95+y*math.cos(A)-z*math.sin(A),.16+y*math.sin(A)+z*math.cos(A))
    for x in(0,-.42,-.84,-1.26):cube('raf',(x,LEN/2-.1,-.06),(.05,LEN,.12),WOOD,.003,R);cube('joi',(x-.05 if x else -.05,.1,.05),(.05,2.4,.1),WOOD,.003)
    for x in(-.235,-.66,-1.08):cube('in',(x,.12,.055),(.36,2.35,.1),INS,.02)
    cube('pb',(-.62,.1,-.007),(1.5,2.4,.0125),PLAS)
    gap=1.32
    if shot=='leak':
        for a,b in((-.2,gap-.1),(gap+.12,LEN)):cube('fe',(-.62,(a+b)/2,.0015),(1.36,b-a,.003),FELT,0,R)
        cube('fe',(-.86,gap,.0015),(.9,.23,.003),FELT,0,R)
        for q,(w,an) in enumerate(((.05,-.7),(.07,-1.1),(.045,-.5))):
            o=cube('rag',(0,0,0),(.09,w,.002),FELT,0,R);o.location=(-.02-q*.13,gap+.11,-.02);o.rotation_euler=(an,.1*q,.1)
    g,wd,tl,th,M_=(.2,.25,.5,.006,SLATE) if shot=='leak' else (.1,.165,.265,.012,CLAY)
    nb=int(LEN/g)
    for k in range(nb):cube('bat',(-.62,.02+k*g,.0155),(1.36,.05 if g>.15 else .038,.025),WOOD,.001,R)
    lap=math.atan2(th*2.1,tl)
    for k in range(-1,nb-(1 if g>.15 else 2)):
        for i in range(9 if g<.15 else 6):
            x=.045-wd/2-i*wd-(wd/2 if k%2 else 0);y=.02+k*g+g-tl/2+g*.5
            if shot=='leak' and i==0 and abs(y-gap)<g*.55:hole=(x,y);continue
            o=cube('sl',(x+random.uniform(-.001,.001),y,.028+th*1.6),(wd-.004,tl,th),M_,.0015,R);o.rotation_euler=(lap+random.uniform(-.003,.003),0,random.uniform(-.004,.004))
    if shot=='leak':
        # the slipped slate, sitting lower down the roof
        o=cube('slip',(hole[0]+.01,hole[1]-.33,.028+th*4.2),(wd-.004,tl,th),SLATE,.0015,R);o.rotation_euler=(lap*1.2,0,.13)
        en=W3(gap+.02,.0,.03);rain(150,(-1.3,.3),(-1.3,1.2),(.4,2.9))
        # in through the gap, down the near side of the rafter, off its lower edge, onto the ceiling
        a=W3(gap+.02,-.03,.0285);b=W3(gap-.08,-.1,.0285);c=W3(.42,-.112,.0285);d=(c[0]+.004,c[1],.115)
        follow([(en[0],en[1],en[2]+.7),en],10,3.2,.006,WAT,0,jit=.02);trickle([a,b,c],.0052,.15,1.25,WAT);trickle([a,(b[0],b[1]+.02,b[2]-.03),W3(.75,-.095,.0285)],.0032,.4,1.7,WAT);follow([a,b,c],16,.75,.0075,WAT,.2,jit=.002,stretch=1.9);follow([c,d],4,1.5,.008,WAT,1.2,stretch=1.4)
        area((2.6,-1.8,2.6),(0,0,1),1.1,85,(1,.82,.62));area((1.6,2.2,2.4),(0,.2,1.2),1,60,(.5,.72,1));area((1.6,-.4,.3),(0,0,.6),.6,14,(1,.75,.5))
        p0=W3(gap,.0,0);path_cam([(0,(1.55,p0[1]-.95,p0[2]+.62),(-.05,p0[1]+.02,p0[2]+.02)),(SEC,(1.9,c[1]-.75,c[2]+.55),(-.05,c[1]+.12,c[2]+.12))],32,5)
    else:
        G=W3(1.02,.05,.0)
        # water driven up under the lap, over the batten and down into the loft
        for x in(.03,-.0):
            s=W3(.93,.055,x);t1=W3(1.16,.036,x);t2=W3(1.17,.0,x+.0);t3=W3(1.1,-.03,.0285);t4=W3(.55,-.112,.0285)
            trickle([s,t1,t2,t3,t4] if x else [t3,W3(.8,-.09,.0285)],.0048 if x else .003,.05 if x else .7,1.5,WAT);follow([s,t1,t2,t3,t4],16 if x else 8,.85,.007,WAT,.1 if x else .3,jit=.002,stretch=1.9)
        follow([t4,(t4[0],t4[1],.12)],5,1.5,.008,WAT,.9,stretch=1.4)
        # the jet and its spray
        J=W3(.9,.06,.0);S0=(J[0]+.1,J[1]-.62,J[2]+.34)
        for q in range(90):
            o=ball(random.uniform(.002,.005),SHEETR,None,8);ph=random.random();dv=Vector((random.uniform(-.25,.3),random.uniform(-.5,.35),random.uniform(.25,.8)));e=Vector(J)+Vector((random.uniform(-.05,.03),random.uniform(-.05,.05),0))
            for f in range(N):
                u=(f/FPS*2.2+ph)%1;p=Vector(S0).lerp(e,u/.35) if u<.35 else e+dv*(u-.35)*.7+Vector((0,0,-1.2*(u-.35)**2));o.location=p;o.keyframe_insert('location',frame=f)
        o=cyl(S0,tuple(Vector(S0).lerp(Vector(J),-.75)),.009,mat('steel',(.6,.62,.64),.25,1));o=cyl(tuple(Vector(S0).lerp(Vector(J),.02)),tuple(Vector(S0).lerp(Vector(J),-.16)),.017,BLK)
        # the fan of the jet itself
        JM=mat('jm',(.85,.93,1),.2,emit=.5);JM.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.4
        for q in range(150):
            # short bright streaks that shoot from the nozzle and open into a fan
            e=Vector(J)+Vector((random.gauss(0,.045),random.gauss(0,.022),random.gauss(0,.022)));D=e-Vector(S0);ln=random.uniform(.05,.16);o=cyl((0,0,-ln/2),(0,0,ln/2),random.uniform(.0008,.0022),JM,6);o.rotation_mode='QUATERNION';o.rotation_quaternion=D.to_track_quat('Z','Y');ph=random.random()
            for f in range(N):o.location=Vector(S0)+D*(.06+.88*((ph+f*.37)%1));o.keyframe_insert('location',frame=f)
        area((2.4,-1.8,2.6),(0,0,1),1.1,80,(1,.84,.66));area((1.6,2.2,2.4),(0,.2,1.2),1,55,(.5,.72,1));area((1.6,-.4,.3),(0,0,.6),.6,12,(1,.75,.5))
        path_cam([(0,(1.35,G[1]-.75,G[2]+.5),(-.05,G[1]-.02,G[2]+.03)),(SEC,(1.75,G[1]-.75,G[2]+.05),(-.05,G[1]-.1,G[2]-.2))],32,5)
if shot=='edge':
    # flat roof cut at x=0: brick wall at +y, open edge with gutter at -y
    BM=brick();cube('wall',(-.7,1.12,.9),(1.4,.22,2.4),BM)
    LAB+=[('Edge trim',(0,-1.02,.255)),('One sheet of rubber',(-.05,-.2,.262)),('Rubber goes up the wall',(0,1.0,.36)),('Lead covers the top',(0,.99,.47))]
    for x in(-.03,-.43,-.83,-1.23):cube('jo',(x,0,.0),(.05,2.02,.15),WOOD,.003)
    cube('ce',(-.7,0,-.082),(1.4,2.02,.0125),PLAS);cube('vc',(-.7,0,.079),(1.4,2.02,.004),mat('vc',(.02,.09,.2),.3));cube('de',(-.7,0,.09),(1.4,2.02,.018),PLY)
    cube('pir',(-.7,0,.155),(1.4,2.02,.11),FOAM,.002);cube('foil',(-.7,0,.2115),(1.4,2.02,.0025),mat('foil',(.75,.76,.78),.25,1));cube('ply',(-.7,0,.222),(1.4,2.02,.018),PLY)
    cube('fas',(-.7,-1.02,.09),(1.4,.02,.3),mat('fas',(.75,.75,.73),.45),.002)
    RT=.007;cube('rub',(-.7,-.01,.2345),(1.4,2.02,RT),RUB,.002)
    # corner fillet and upstand in one piece with the sheet
    cube('up',(-.7,1.0065,.33),(1.4,RT,.19),RUB,.002);o=cube('cv',(-.7,.982,.258),(1.4,.05,RT),RUB,.002);o.rotation_euler=(math.radians(45),0,0)
    cube('dr',(-.7,-1.0335,.2),(1.4,.004,.09),mat('trim',(.03,.032,.036),.3,.4),.001);cube('dt',(-.7,-1.0,.2405),(1.4,.07,.005),mat('trim2',(.03,.032,.036),.3,.4),.002)
    cube('ld',(-.7,.9985,.425),(1.4,.004,.13),LEAD,.001);cube('lt',(-.7,1.015,.4895),(1.4,.035,.004),LEAD,.001);o=cube('lk',(-.7,.9935,.361),(1.4,.004,.02),LEAD,.001);o.rotation_euler=(-.4,0,0)
    # half round gutter
    bpy.ops.mesh.primitive_cylinder_add(radius=.056,depth=1.4,vertices=64,location=(-.7,-1.105,.135),rotation=(0,math.pi/2,0));o=bpy.context.object;import bmesh
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[f for f in bm.faces if len(f.verts)>4 or (o.matrix_world@f.calc_center_median()).z>.137],context='FACES');bm.to_mesh(o.data);bm.free();s=o.modifiers.new('s','SOLIDIFY');s.thickness=.004;o.data.materials.append(BLK);[setattr(p,'use_smooth',True) for p in o.data.polygons]
    cube('fl',(0,0,-1.6),(14,14,.04),FL)
    # a sheet of light runs over the rubber
    area((1.6,-2.2,2.0),(-.3,-.4,.2),1,75,(1,.82,.62));area((1.6,1.0,2.4),(-.4,.3,.2),1.2,60,(.6,.78,1));area((-1.6,-1.2,1.5),(-.5,0,.24),1.4,45,(1,.86,.7));area((1.7,0,.2),(0,0,.1),1,22,(1,.9,.8))
    h=SEC*.42;path_cam([(0,(1.25,-1.95,.95),(-.12,-.98,.17)),(h,(1.6,-1.5,1.0),(-.12,-.5,.2)),(SEC*.78,(1.45,-.02,.98),(-.12,.93,.32)),(SEC,(1.35,.08,.95),(-.12,.95,.34))],34)
if shot=='fall':
    BM=brick();cube('fl',(0,0,-.02),(16,16,.04),FL);R=emp('T');R.location=(0,.9,1.5)
    for d in((0,.86,1.5,.1,3.0),):pass
    WL=cube('w',(0,0,.72),(2.6,1.8,1.44),BM);cube('house',(0,1.25,1.7),(4.6,.7,3.4),BM)
    GL=mat('win',(1,.5,.17),.15,emit=.75)
    im=opt('--room','')
    if im:
        # a real room behind the glass
        nt=GL.node_tree;b=nt.nodes['Principled BSDF'];tx=nt.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(os.path.abspath(im));tc=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/1.9,1,1/1.08);mp.inputs['Location'].default_value=(.5,0,.5);sx=nt.nodes.new('ShaderNodeSeparateXYZ');cx=nt.nodes.new('ShaderNodeCombineXYZ')
        nt.links.new(tc.outputs['Object'],mp.inputs[0]);nt.links.new(mp.outputs[0],sx.inputs[0]);nt.links.new(sx.outputs[0],cx.inputs[0]);nt.links.new(sx.outputs[2],cx.inputs[1]);nt.links.new(cx.outputs[0],tx.inputs[0]);nt.links.new(tx.outputs[0],b.inputs['Emission Color']);b.inputs['Base Color'].default_value=(.02,.02,.02,1);b.inputs['Emission Strength'].default_value=1.3
    cube('d',(0,-.901,.56),(1.9,.01,1.08),GL)
    for x in(-.95,-.32,.32,.95):cube('fr',(x,-.915,.56),(.035,.03,1.12),BLK,.003)
    for z in(.02,1.1):cube('fr',(0,-.915,z),(1.93,.03,.035),BLK,.003)
    cube('rf',(0,-.92,.05),(2.8,1.94,.1),RUB,.004,R);cube('fc',(0,-1.9,-.012),(2.8,.02,.2),mat('fas',(.6,.6,.58),.45),.003,R)
    bpy.ops.mesh.primitive_cylinder_add(radius=.07,depth=2.8,vertices=64,location=(0,0,0),rotation=(0,math.pi/2,0));o=bpy.context.object;import bmesh
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[f for f in bm.faces if len(f.verts)>4 or (o.matrix_world@f.calc_center_median()).z>.002],context='FACES');bm.to_mesh(o.data);bm.free();s=o.modifiers.new('s','SOLIDIFY');s.thickness=.006;o.data.materials.append(BLK);[setattr(p,'use_smooth',True) for p in o.data.polygons];o.parent=R;o.location=(0,-1.985,.03)
    # standing water: a wavy sheet that slides off when the roof tips
    bpy.ops.mesh.primitive_cylinder_add(radius=1,depth=.02,vertices=96);w_=bpy.context.object
    for v in w_.data.vertices:
        a=math.atan2(v.co.y,v.co.x);k=1+.13*math.sin(3*a+1)+.08*math.sin(5*a);v.co.x*=k;v.co.y*=k
    w_.data.materials.append(SHEET);w_.parent=R;tt=SEC*.36
    for f in range(N):
        t=f/FPS;u=ease((t-tt)/(SEC*.3));R.rotation_euler=(math.radians(5.2)*u,0,0);R.keyframe_insert('rotation_euler',frame=f);s=ease((t-tt-.1)/(SEC*.36));w_.location=(0,-.95-.8*s,.103);w_.hide_render=s>.93;w_.keyframe_insert('hide_render',frame=f);w_.scale=(.95*(1-.35*s),max(.62*(1-s),.001),1-.7*s);w_.keyframe_insert('location',frame=f);w_.keyframe_insert('scale',frame=f)
    # the front wall comes down with the roof, so its top never shows through
    WL.shape_key_add(name='b');sk=WL.shape_key_add(name='low')
    for v in WL.data.vertices:
        if v.co.z>0 and v.co.y<0:sk.data[v.index].co.z-=.107
    for f in range(N):sk.value=ease((f/FPS-tt)/(SEC*.3));sk.keyframe_insert('value',frame=f)
    # rainwater runs down the slope in thin streams and into the gutter
    for q in range(17):
        x=-1.28+q*.16+random.uniform(-.05,.05);y=random.uniform(-1.05,-.25);P_=[(x,y,.103)]
        while y>-1.75:y-=random.uniform(.16,.3);x+=random.uniform(-.035,.035);P_.append((x,max(y,-1.86),.103))
        P_+=[(x,-1.915,.1),(x,-1.96,.02)];t0=tt+.2+random.random()*.45;trickle(P_,random.uniform(.004,.0065),t0,t0+.75,SHEET,R)
    area((-3,-3.4,3.8),(0,-.4,1.3),1.3,170,(1,.82,.62));area((3.2,-1.6,3.6),(0,-.4,1.4),1.3,150,(.55,.75,1));area((0,-1.2,4.2),(0,-.6,1.6),1.8,70,(.9,.95,1))
    camkey(((-1.9,-4.4,3.1),(0,-.75,1.2)),((-2.9,-3.8,2.8),(0,-.85,1.2)),33)
exec(TAIL)
json.dump([[[n]+list(wv(sc,cam,Vector(p)))[:3] for n,p in LAB] for q in range(N) if not sc.frame_set(q)],open(OUT+'/labels.json','w'))
for q in fr:
    p=f'{OUT}/{shot}_{q:04d}.jpg'
    if os.path.exists(p) and '--frames' not in av:continue
    sc.frame_set(q);r.filepath=p;t=time.time();bpy.ops.render.render(write_still=True);print('F',shot,q,round(time.time()-t,1),flush=True)
