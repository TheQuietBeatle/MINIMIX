"""Reads the finished gerber and drill files back and rebuilds the wiring from the copper alone."""
import json,sys,re,glob
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
from shapely.strtree import STRtree
def gerber(fn):
    """tiny independent reader: returns list of (polarity, shape)"""
    ap={};cur=None;pol='D';x=y=0;reg=None;o=[]
    for t in re.findall(r'%[^%]*%|[^*%]+\*',open(fn).read()):
        t=t.strip().strip('%').rstrip('*').strip()
        if t.startswith('ADD'):
            m=re.match(r'ADD(\d+)([CO]),([\d.]+)(?:X([\d.]+))?',t); ap[int(m[1])]=(m[2],float(m[3]),float(m[4] or m[3]))
        elif t in('LPD','LPC'): pol=t[2]
        elif t=='G36': reg=[]
        elif t=='G37': o.append((pol,Polygon(reg).buffer(0)));reg=None
        elif re.fullmatch(r'D\d+',t): cur=ap[int(t[1:])]
        elif (m:=re.fullmatch(r'X(-?\d+)Y(-?\d+)D0([123])',t)):
            X,Y=int(m[1])/1e6,int(m[2])/1e6
            if reg is not None: reg.append((X,Y))
            elif m[3]=='1': o.append((pol,LineString([(x,y),(X,Y)]).buffer(cur[1]/2,16)))
            elif m[3]=='3':
                k,w,h=cur; r=min(w,h)/2; o.append((pol,LineString([(X-w/2+r,Y-h/2+r),(X+w/2-r,Y+h/2-r)]).buffer(r,16) if w!=h else Point(X,Y).buffer(r,16)))
            x,y=X,Y
    return o
def copper(fn):
    # apply dark and clear in order
    acc=[];cur=None
    from itertools import groupby
    a=Polygon()
    for p,g in groupby(gerber(fn),key=lambda q:q[0]):
        u=unary_union([q[1] for q in g]); a=a.union(u) if p=='D' else a.difference(u)
    return list(a.geoms)
D="out/gerbers/MiniMixDesk-"
cu=[copper(D+"F_Cu.gtl"),copper(D+"B_Cu.gbl")]
edge=unary_union([q[1] for q in gerber(D+"Edge_Cuts.gm1")]); from shapely.ops import polygonize
pts=[(int(a)/1e6,int(b)/1e6) for a,b in re.findall(r'X(-?\d+)Y(-?\d+)D0[12]',open(D+"Edge_Cuts.gm1").read())]; board=Polygon(pts)
holes=[];tool={};cur=None
for l in open(D+"PTH.drl"):
    if m:=re.match(r'T(\d+)C([\d.]+)',l): tool[int(m[1])]=float(m[2])
    elif m:=re.match(r'T(\d+)$',l): cur=tool.get(int(m[1]))
    elif m:=re.match(r'X([-\d.]+)Y([-\d.]+)',l): holes.append((float(m[1]),float(m[2]),cur))
par=list(range(len(cu[0])+len(cu[1])));
def f(a):
    while par[a]!=a:a=par[a]
    return a
trees=[STRtree(c) for c in cu]
def at(ly,p): 
    r=[i for i in trees[ly].query(p) if cu[ly][i].intersects(p)]; return r
ring=9
for x,y,d in holes:
    c=Point(x,y).buffer(d/2); a=[at(0,c),at(1,c)]; assert len(a[0])==1 and len(a[1])==1,(x,y,a)
    par[f(a[0][0])]=f(len(cu[0])+a[1][0])
    for l in(0,1): ring=min(ring,cu[l][a[l][0]].exterior.distance(Point(x,y))-d/2) if d<1 else ring
# expected nets, straight from the wiring table spec, with pad positions from the design
sys.argv=sys.argv[:1]
import design as Z
grp={}
for p in Z.pads():
    k=f(at(0,Point(p["hx"],p["hy"]).buffer(p["d"]/2))[0]); grp.setdefault(k,set()).add((p["part"],p["pad"]))
got={frozenset(g) for g in grp.values()}
want={frozenset(tuple(x) for x in v) for v in Z.NETS.values()}
single={frozenset([(p["part"],p["pad"])]) for p in Z.pads() if (p["part"],p["pad"]) not in Z.PADNET}
print("wiring from copper equals spec:",got==want|single,len(want),"nets",len(single),"unused pads")
for g in (got^(want|single)): print("DIFF",sorted(g))
# every one of the 68 wires
P={q:i for i,g in enumerate(got) for q in g}; ok=0
inv={}; [inv.setdefault(v,[]).append(str(k)) for k,v in Z.PICO.items()]
for c in Z.SPEC["connections"]:
    s=[]
    for e in(c["from"],c["to"]):
        a,b=e.split("."); s.append({P[("U1",k)] for k in inv[b]} if a=="BOARD" else {P[(a,b)]})
    ok+=s[0]==s[1]
print("wires found on the board:",ok,"of",len(Z.SPEC["connections"]))
mn=9
for l in(0,1):
    for i,q in enumerate(cu[l]):
        for j in trees[l].query(q.buffer(.5)):
            if j>i: mn=min(mn,q.distance(cu[l][j]))
print("smallest gap between different copper %.3f mm"%mn)
print("smallest copper to board edge %.3f"%min(q.distance(board.exterior) for l in(0,1) for q in cu[l]), "all inside",all(board.contains(q) for l in(0,1) for q in cu[l]))
print("smallest via/hole ring (holes under 1 mm) %.3f"%ring)
hh=min(((a[0]-b[0])**2+(a[1]-b[1])**2)**.5-(a[2]+b[2])/2 for i,a in enumerate(holes) for b in holes[:i]); print("smallest wall between holes %.3f"%hh, len(holes),"holes")
hc=9
hp={(p["hx"],p["hy"]) for p in Z.pads()}
print("thin copper check (0.2 mm opening):",[round(sum(q.area for q in cu[l])-unary_union(cu[l]).buffer(-.1).buffer(.1).area,2) for l in(0,1)],"mm2 lost")
print("board",[round(b,2) for b in board.bounds])
