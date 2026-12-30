"""Shots for motion.py. cam keys: x,y centre of the picture (0-1), z zoom, d fly towards it (0-0.6), dx,dy step sideways, r roll, e easing. Times: see when() in motion.py."""
import numpy as np
def fit(a,b):
    import cv2
    return lambda:cv2.findHomography(np.float32(a),np.float32(b))[0]
# the same point in both photos (pixels), and how much larger the first photo shows it
_P={'bath_a>bath_b':(690,580,563,640,1.27),'stairs_a>stairs_b':(640,1400,520,1100,1.40),'land_a>land_b':(690,1060,700,1170,1.27),'kit_a>kit_b':(740,830,905,840,1.38),'live_a>live_b':(820,690,990,760,1.05),'up_a>up_b':(700,1050,500,900,1.36),'stripe5>stripe3':(412,865,597,1049,1.48)}
PAIRS={}
for k,(a,b,c,d,r) in _P.items():
    x,y=k.split('>');PAIRS[k]=(a,b,c,d,r);PAIRS[y+'>'+x]=(c,d,a,b,1/r)
PAIRS['H:bath_a>bath_b']=fit([(577,410),(815,430),(795,745),(575,747),(283,910),(388,423),(310,1235),(833,1165)],[(460,510),(650,515),(660,765),(487,778),(280,895),(320,533),(355,1165),(845,1000)])
# how much the depth is smoothed: more where long straight timbers or spindles would bend
SOFT=dict(land_b=60,stairs_b=60,up_b=50,ensuite_b=50,stairs_a=90,land_a=55,live_b=26,up2_a=40,up_a=40,kit_b=24)
REELS={
'walls':dict(hook=['WOULD YOU DARE','TO LOOK BEHIND','YOUR WALLS?'],gold=2,end='Save this for later.',bpm=112,shots=[
 dict(at='0',src='bath_a',to='bath_b',cam=[dict(t='+0',x=.5,y=.44,z=1.45,d=.22,r=-16,dx=.10),dict(t='+.5',x=.5,y=.42,z=1.0,d=0,r=0,dx=0,e='out'),dict(t='0:look',x=.5,y=.42,z=1.04,d=.02,r=1,e='lin'),dict(t='0:behind',x=.5,y=.42,z=1.3,d=.16,r=-4,e='in'),dict(t='-0',z=1.02,d=.34,r=-5,dx=.10,e='out')],brk=dict(t=['0:behind','0:behind+1.0'],style='explode',grid=(9,15),org=(.52,.34),spread=.42)),
 dict(at='1',tr='crash',src='live_b',cam=[dict(t='+0',x=.62,y=.45,z=1.0,dx=-.16,r=7),dict(t='-0',x=.62,y=.45,z=1.1,d=.46,dx=.12,r=-6,e='lin')]),
 dict(at='1:before',tr='whipL',src='land_b',cam=[dict(t='+0',x=.55,y=.55,z=1.0,dx=.18,dy=.05,r=-8),dict(t='-0',x=.6,y=.55,z=1.15,d=.34,dx=-.14,r=5,e='lin')]),
 dict(at='2',tr='spin',src='ensuite_b',cam=[dict(t='+0',x=.5,y=.5,z=1.0,d=0,dy=.12),dict(t='-0',x=.62,y=.6,z=1.3,d=.20,dy=-.04,r=5,e='lin')]),
 dict(at='2:pipes-.1',tr='crash',src='bath_b',to='bath_a',cam=[dict(t='+0',x=.44,y=.52,z=1.25,dx=-.12),dict(t='2:hide',x=.42,y=.56,z=1.45,d=.18,dx=.06,r=-3,e='out'),dict(t='2:timber',x=.46,y=.5,z=1.35,d=.14,dx=0,r=0),dict(t='-0',x=.476,y=.44,z=1.14,d=.05,r=2)],labels={'PIPES':('2:pipes',560,1025,760,1210),'CISTERN':('2:cistern',425,985,300,640)},brk=dict(t=['2:timber','2:timber+.75'],style='flip',grid=(9,15),mode=0,org=(.46,.55),spread=.55)),
 dict(at='3',tr='whipR',src='kit_b',to='kit_a',cam=[dict(t='+0',x=.45,y=.3,z=1.05,dx=.14,dy=-.10,r=7),dict(t='3:kitchen+.1',x=.5,y=.42,z=1.05,d=.08,dx=-.05,dy=0,r=-3,e='lin'),dict(t='3:pipe',x=.60,y=.27,z=1.85,d=.06,dx=0,r=-9,e='snap'),dict(t='3:cable-.12',x=.62,y=.27,z=1.95,d=.10,r=-6,e='lin'),dict(t='3:cable+.18',x=.75,y=.43,z=1.7,d=.06,r=8,e='snap'),dict(t='3:long',x=.75,y=.43,z=1.85,d=.12,r=5,e='lin'),dict(t='3:units-.35',x=.70,y=.46,z=1.15,d=.1,dx=0,r=0),dict(t='-0',x=.70,y=.47,z=1.1,d=.30,r=0,e='lin')],labels={'HEATING PIPES':('3:every+.12',700,350,540,1000,'3:cable-.02'),'CABLES':('3:cable+.05',1075,735,420,700,'3:long+.1')},brk=dict(t=['3:units-.3','3:units+.6'],style='explode',rev=1,grid=(10,17),mode=2,org=(.7,.5),spread=.6)),
 dict(at='4',tr='roll',src='up_b',cam=[dict(t='+0',x=.45,y=.45,z=1.0,dy=-.10,r=-6),dict(t='-0',x=.47,y=.34,z=1.2,d=.44,dy=.05,r=4,e='lin')]),
 dict(at='4:wrapped+.1',tr='whipD',src='stairs_b',to='stairs_a',cam=[dict(t='+0',x=.45,y=.6,z=1.0,dx=-.12,r=9),dict(t='4:nobody+.2',x=.45,y=.6,z=1.12,d=.12,dx=.04,r=0,e='out'),dict(t='-0',x=.52,y=.55,z=1.12,d=.17,r=-6,e='in')],brk=dict(t=['4:nobody+.2','4:nobody+1.1'],style='explode',grid=(11,18),org=(.45,.62),spread=.4)),
 dict(at='5',tr='crash',src='live_b',to='live_a',cam=[dict(t='+0',x=.70,y=.45,z=1.0,dx=-.12,r=5),dict(t='-0',x=.70,y=.45,z=1.05,d=.30,dx=.10,r=-3,e='lin')],brk=dict(t=['5:boards-.05','5:boards+.7'],style='flip',grid=(10,14),mode=1,spread=.6)),
 dict(at='5:all-.1',tr='whipL',src='land_b',to='land_a',cam=[dict(t='+0',x=.57,y=.60,z=1.05,dx=.12,r=-6),dict(t='-0',x=.57,y=.60,z=1.0,d=.26,dx=-.05,r=2,e='lin')],brk=dict(t=['5:all+.1','5:all+.85'],style='planks',grid=(13,2),mode=3,spread=.45)),
 dict(at='6',tr='spin',src='up2_a',cam=[dict(t='+0',x=.45,y=.55,z=1.25,d=.34,r=6),dict(t='-0',x=.47,y=.42,z=1.0,d=0,r=-3,e='out')]),
 dict(at='6:before',tr='crash',src='bath_a',to='bath_b',cam=[dict(t='+0',x=.5,y=.44,z=1.1,dx=.1,r=-4),dict(t='-0',x=.5,y=.46,z=1.2,d=.2,dx=-.08,r=4,e='lin')],brk=dict(t=['6:walls-.1','6:walls+.65'],style='explode',grid=(9,15),org=(.4,.55),spread=.4)),
 dict(at='6:photograph-.1',tr='whipR',src='kit_b',cam=[dict(t='+0',x=.5,y=.34,z=1.1,dx=.05),dict(t='-0',x=.5,y=.34,z=1.2,d=.12,e='lin')],snap=dict(t=['+.42'],to=[(330,640,-9)])),
 dict(at='6:every+.05',tr='whipL',src='bath_b',cam=[dict(t='+0',x=.45,y=.54,z=1.35),dict(t='-0',x=.45,y=.54,z=1.45,d=.12,e='lin')],snap=dict(t=['+.36'],to=[(760,700,8)])),
 dict(at='6:and-.05',tr='whipR',src='live_b',cam=[dict(t='+0',x=.45,y=.35,z=1.0),dict(t='-0',x=.45,y=.35,z=1.15,d=.12,e='lin')],snap=dict(t=['6:cable+.12'],to=[(530,1020,-3)])),
 dict(at='7',tr='crash',src='bath_a',cam=[dict(t='+0',x=.45,y=.52,z=1.02,dx=-.06),dict(t='7:where',x=.45,y=.56,z=1.14,d=.10,dx=.04),dict(t='-0',x=.40,y=.58,z=1.28,d=.16,dx=0,e='out')],xray=dict(src='bath_b',t=['+.25','7:photos','7:show','7:where','7:drill'],to=[(640,560,0),(640,560,250),(560,830,300),(470,1010,330),(430,1000,360)])),
 dict(at='8',tr='crash',src='kit_a',end=1,cam=[dict(t='+0',x=.5,y=.5,z=1.3),dict(t='-0',z=1.0,e='out')])]),
'stripes':dict(hook=['WOULD YOU','DARE TO GO','STRIPED?'],gold=2,end='Would you dare?',bpm=116,shots=[
 dict(at='0',src='stripe3',to='stripe5',cam=[dict(t='+0',x=.45,y=.4,z=1.7,d=.15,r=22),dict(t='+.5',x=.5,y=.5,z=1.0,d=0,r=0,e='out'),dict(t='0:stripes-.2',x=.46,y=.62,z=1.12,d=.08,r=-3,e='in'),dict(t='-0',x=.44,y=.60,z=1.05,d=.32,r=5,e='out')],brk=dict(t=['0:stripes-.25','0:stripes+.7'],style='flip',grid=(12,10),mode=1,spread=.6)),
 dict(at='1',tr='crash',src='stripe5',cam=[dict(t='+0',x=.5,y=.45,z=1.0,dx=.10,r=-8),dict(t='-0',x=.45,y=.5,z=1.2,d=.42,dx=-.08,r=6,e='lin')]),
 dict(at='1:started',tr='spin',src='stripe4',to='stripe1',cam=[dict(t='+0',x=.45,y=.4,z=1.0,dx=-.10,r=6),dict(t='1:hexagon-.4',x=.4,y=.6,z=1.2,d=.26,r=-4,e='lin'),dict(t='1:tiles',x=.45,y=.62,z=1.0,d=0,dy=.1,r=0),dict(t='-0',x=.45,y=.55,z=1.12,d=.34,dy=-.05,r=5,e='lin')],brk=dict(t=['1:hexagon-.45','1:hexagon+.55'],style='explode',rev=1,grid=(8,11),mode=4,xy=(.5,.6),spread=.65)),
 dict(at='2',tr='roll',src='stripe3',cam=[dict(t='+0',x=.25,y=.25,z=1.9,r=-28),dict(t='2:curve',x=.44,y=.26,z=1.9,d=.1,r=0,e='io'),dict(t='-0',x=.58,y=.44,z=1.7,d=.16,r=30,e='io')]),
 dict(at='2:tiles',tr='whipU',src='stripe5',to='stripe3',cam=[dict(t='+0',x=.56,y=.5,z=1.5,d=.12,r=22),dict(t='2:cut',x=.45,y=.3,z=1.5,d=.12,r=-8),dict(t='-0',x=.45,y=.12,z=1.05,d=.16,r=6,e='out')],brk=dict(t=['2:cut','2:cut+.95'],style='explode',grid=(18,8),org=(.4,.3),mode=0,spread=.5)),
 dict(at='3',tr='whipL',src='stripe2',cam=[dict(t='+0',x=.55,y=.5,z=1.0,dx=-.14,r=-7),dict(t='3:shower',x=.50,y=.48,z=1.5,d=.2,dx=0,r=0,e='io'),dict(t='3:lines',x=.50,y=.48,z=2.3,d=.38,dx=.05,r=5,e='snap'),dict(t='-0',x=.52,y=.5,z=1.0,d=.10,r=-4,e='snap')]),
 dict(at='4',tr='crash',src='stripe4',cam=[dict(t='+0',x=.75,y=.16,z=1.9,dx=.12,r=9),dict(t='-0',x=.75,y=.16,z=1.6,d=.2,dx=-.12,r=-6,e='lin')]),
 dict(at='4:brushed',tr='spin',src='stripe6',cam=[dict(t='+0',x=.68,y=.4,z=1.2,dy=.10,r=-8),dict(t='-0',x=.68,y=.36,z=1.5,d=.24,dy=-.05,r=5,e='lin')]),
 dict(at='4:warm-.1',tr='whipR',src='stripe7',cam=[dict(t='+0',x=.55,y=.35,z=1.05,dx=.12,r=8),dict(t='-0',x=.60,y=.24,z=1.5,d=.26,dx=-.08,r=-7,e='lin')]),
 dict(at='5',tr='crash',src='stripe5',end=1,cam=[dict(t='+0',x=.5,y=.5,z=1.3),dict(t='-0',z=1.0,e='out')])])}
