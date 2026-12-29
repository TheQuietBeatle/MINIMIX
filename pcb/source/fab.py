"""Gerber + drill files and the picture, from design.py and routes.json"""
from design import *
import os, zipfile, datetime
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from HersheyFonts import HersheyFonts
R=json.load(open("routes.json")); HW,VD,VH,CLR=.15,.8,.4,.3
OUT="out/gerbers"; os.makedirs(OUT,exist_ok=True)
P=pads(); BOARD=Polygon(outline())
def capsule(p,grow=0):
    r=min(p["w"],p["h"])/2; dx,dy=p["w"]/2-r,p["h"]/2-r
    g=LineString([(p["cx"]-dx,p["cy"]-dy),(p["cx"]+dx,p["cy"]+dy)]) if dx or dy else Point(p["cx"],p["cy"])
    return g.buffer(r+grow,32)
net=lambda p:PADNET.get((p["part"],p["pad"]))
def pour(ly):
    area=BOARD.buffer(-.5,join_style=2)
    cut=[box(a,b,c,d) for l,a,b,c,d in KEEP if l=="both" or l==("top","bot")[ly]]
    cut+=[capsule(p,CLR) for p in P if net(p)!="GND"]
    cut+=[LineString([t[2:4],t[4:6]]).buffer(HW+CLR) for t in R["tracks"] if t[1]==ly and t[0]!="GND"]
    cut+=[Point(v[1],v[2]).buffer(VD/2+CLR) for v in R["vias"] if v[0]!="GND"]
    # thermal gaps round GND pads, bridged by four 0.4 mm spokes
    spokes=[]
    for p in P:
        if net(p)=="GND":
            cut.append(capsule(p,.3))
            L=1.2
            for dx,dy in((1,0),(0,1)):
                ex,ey=(p["w"]/2+L*.6)*dx,(p["h"]/2+L*.6)*dy
                spokes.append(LineString([(p["cx"]-ex,p["cy"]-ey),(p["cx"]+ex,p["cy"]+ey)]).buffer(.2,cap_style=2))
    a=area.difference(unary_union(cut)); a=a.buffer(-.13).buffer(.13)
    hard=unary_union([box(k[1],k[2],k[3],k[4]) for k in KEEP if k[0]=="both" or k[0]==("top","bot")[ly]]+cut[len([1 for k in KEEP if k[0]=="both" or k[0]==("top","bot")[ly]]):][:0]
        +[capsule(p,CLR) for p in P if net(p)!="GND"]+[LineString([t[2:4],t[4:6]]).buffer(HW+CLR) for t in R["tracks"] if t[1]==ly and t[0]!="GND"]+[Point(v[1],v[2]).buffer(VD/2+CLR) for v in R["vias"] if v[0]!="GND"])
    a=unary_union([a,unary_union(spokes).intersection(area).difference(hard)])
    # keep only pieces joined to GND copper
    g=unary_union([capsule(p) for p in P if net(p)=="GND"]+[Point(v[1],v[2]).buffer(VD/2) for v in R["vias"] if v[0]=="GND"]
        +[LineString([t[2:4],t[4:6]]).buffer(HW) for t in R["tracks"] if t[1]==ly and t[0]=="GND"])
    return [q.simplify(.005) for q in (a.geoms if a.geom_type=="MultiPolygon" else [a]) if q.intersects(g) and q.area>1]
POUR=[pour(0),pour(1)]
F=HersheyFonts(); F.load_default_font("futural")
def text(s,x,y,h=1.2,mirror=False,rot90=False):
    F.normalize_rendering(h); ls=[[(a,b) for a,b in st] for st in F.strokes_for_text(s)]
    xs=[q[0] for l in ls for q in l]; ys=[q[1] for l in ls for q in l]; mx,my=(min(xs)+max(xs))/2,(min(ys)+max(ys))/2
    o=[]
    for l in ls:
        l=[((a-mx)*(-1 if mirror else 1),b-my) for a,b in l]
        if rot90: l=[(-b,a) for a,b in l]
        o.append([(a+x,b+y) for a,b in l])
    return o
def rect(a,b,c,d): return [(a,b),(c,b),(c,d),(a,d),(a,b)]
ST,SB=[],[]
NAMES=["MUTE","SOLO","PAGE","UNDO","PLAY","STOP","REC","LOOP"]; KN=["VOLUME","PAN","SEND","GAIN","EQ","JOG"]
for i,x in enumerate(BTN_X):
    ST+=[[(x-6,10.3),(x-6,19.4)],[(x+6,10.3),(x+6,19.4)],[(x-6,19.4),(x-4.1,19.4)],[(x+4.1,19.4),(x+6,19.4)]]
    ST+=text(f"SW{i+1} {NAMES[i]}",x,15.2,1.2)
def diode(n,x,y,a):
    ls=[rect(-2,-.9,2,.9),[(1.3,-.9),(1.3,.9)],[(1.5,-.9),(1.5,.9)],[(-2,0),(-2.8,0)],[(2,0),(2.8,0)]]
    o=[[tuple(map(sum,zip(rot(*q,a),(x,y)))) for q in l] for l in ls]
    return o+text(n,*(lambda d:(x+d[0],y+d[1]))(rot(-.4,0,a)),.9,rot90=bool(a))
for n,(pk,x,y,a) in PARTS.items():
    if pk=="DO35": ST+=diode(n,x,y,a)
for i,(x,y) in enumerate(ENC):
    ST+=[[(x-6,y+2.2),(x-6,y+5.5),(x-3.8,y+5.5)],[(x+6,y+2.2),(x+6,y+5.5),(x+3.8,y+5.5)],[(x-6,y-2.2),(x-6,y-5.5),(x-3.8,y-5.5)],[(x+6,y-2.2),(x+6,y-5.5),(x+3.8,y-5.5)]]
    ST+=text(f"ENC{i+1}",x,y+1.4,1.3)+text(KN[i],x,y-1.4,1.2)
    for q,dx in(("A",-2.5),("C",0),("B",2.5)): ST+=text(q,x+dx,y-9.2 if i<5 else y-9.3,.9)
for i,p in enumerate(TFT): ST+=text(p,-49.6 if len(p)<4 else -49.9,8.89-2.54*i,.9)
ST+=text("SCREEN",-46.5,11.2,1.1)
ST+=text("MINI MIX DESK v1",-76,0,2.2)+text("Pico W goes UNDER this side, USB to this edge",-74,-4,1.2)+[[(-99.5,-2),(-100.8,0),(-99.5,2)]]
px=X0; SB+=[[(px+.3,-7),(px+.3,7)],[(px+51,-7.9),(px+51,7.9)]]
SB+=text("PICO W HERE, PARTS FACING YOU",px+25,3.5,1.6,True)+text("USB THIS EDGE",px+9,-1,1.4,True)+text("GP0",px+2.0,6.4,1.0,True)+text("VBUS",px+2.4,-6.4,1.0,True)+text("GP15",px+49.6,13,1.0,True)+text("GP16",px+49.6,-13,1.0,True)
SB+=text("MINI MIX DESK v1",20,18,2,True)
# ---------------- gerber
f=lambda v:str(int(round(v*1e6)))
class G:
    def __init__(s,fn,pol="Positive"):
        s.a={}; s.b=[]; s.fn=fn; s.pol=pol
    def ap(s,d):
        s.a.setdefault(d,len(s.a)+10); s.b.append(f"D{s.a[d]}*")
    def line(s,pts,w):
        s.ap(f"C,{w:.4f}"); s.b.append(f"X{f(pts[0][0])}Y{f(pts[0][1])}D02*"); s.b+= [f"X{f(x)}Y{f(y)}D01*" for x,y in pts[1:]]
    def flash(s,x,y,w,h):
        s.ap(f"C,{w:.4f}" if w==h else f"O,{w:.4f}X{h:.4f}"); s.b.append(f"X{f(x)}Y{f(y)}D03*")
    def region(s,ring):
        r=list(ring.coords); s.b+=["G36*",f"X{f(r[0][0])}Y{f(r[0][1])}D02*"]+[f"X{f(x)}Y{f(y)}D01*" for x,y in r[1:]]+["G37*"]
    def save(s,name):
        h=["%TF.GenerationSoftware,MixDesk,generate,1.0*%",f"%TF.FileFunction,{s.fn}*%",f"%TF.FilePolarity,{s.pol}*%","%FSLAX46Y46*%","%MOMM*%","G01*","%LPD*%"]
        h+=[f"%ADD{n}{d}*%" for d,n in s.a.items()]
        open(f"{OUT}/{name}","w").write("\n".join(h+s.b+["M02*"])+"\n")
B="MiniMixDesk"
for ly,(fn,nm) in enumerate((("Copper,L1,Top","F_Cu.gtl"),("Copper,L2,Bot","B_Cu.gbl"))):
    g=G(fn)
    for q in sorted(POUR[ly],key=lambda q:-Polygon(q.exterior).area):
        g.region(q.exterior)
        if q.interiors:
            g.b.append("%LPC*%"); [g.region(i) for i in q.interiors]; g.b.append("%LPD*%")
    for t in R["tracks"]:
        if t[1]==ly: g.line([t[2:4],t[4:6]],2*HW)
    for v in R["vias"]: g.flash(v[1],v[2],VD,VD)
    for p in P: g.flash(p["cx"],p["cy"],p["w"],p["h"])
    g.save(f"{B}-{nm}")
for fn,nm in(("Soldermask,Top","F_Mask.gts"),("Soldermask,Bot","B_Mask.gbs")):
    g=G(fn,"Negative")
    for p in P: g.flash(p["cx"],p["cy"],p["w"]+.1,p["h"]+.1)
    g.save(f"{B}-{nm}")
mask=unary_union([capsule(p,.2) for p in P])
def clip(lines):
    o=[]
    for l in lines:
        d=LineString(l).difference(mask).intersection(BOARD.buffer(-.2))
        for q in getattr(d,"geoms",[d]):
            if q.geom_type=="LineString" and q.length>.05: o.append(list(q.coords))
    return o
ST,SB=clip(ST),clip(SB)
for fn,nm,L in(("Legend,Top","F_Silkscreen.gto",ST),("Legend,Bot","B_Silkscreen.gbo",SB)):
    g=G(fn); [g.line(l,.15) for l in L]; g.save(f"{B}-{nm}")
g=G("Profile,NP"); o=outline(); g.line(o+o[:1],.1); g.save(f"{B}-Edge_Cuts.gm1")
holes={}
for p in P: holes.setdefault(p["d"],[]).append((p["hx"],p["hy"]))
holes[VH]=[(v[1],v[2]) for v in R["vias"]]
d=["M48","; plated holes","METRIC,TZ"]+[f"T{i+1}C{k:.3f}" for i,k in enumerate(sorted(holes))]+["%","G90","G05"]
for i,k in enumerate(sorted(holes)): d+=[f"T{i+1}"]+[f"X{x:.4f}Y{y:.4f}" for x,y in holes[k]]
open(f"{OUT}/{B}-PTH.drl","w").write("\n".join(d+["T0","M30"])+"\n")
with zipfile.ZipFile("out/Mini Mix Desk gerbers.zip","w",zipfile.ZIP_DEFLATED) as z:
    for n in sorted(os.listdir(OUT)): z.write(f"{OUT}/{n}",n)
print({k:len(v) for k,v in holes.items()},"pour",[round(sum(q.area for q in p)) for p in POUR])
json.dump(dict(ST=ST,SB=SB),open("silk.json","w"))
# ---------------- picture
from PIL import Image,ImageDraw
S=16
def view(ly):
    m=ly==1; W,H=int((X1-X0+4)*S),int((Y1-Y0+4)*S); im=Image.new("RGB",(W,H),"#f4f4f2"); dr=ImageDraw.Draw(im)
    X=lambda x:((X1-x) if m else (x-X0))*S+2*S; Y=lambda y:(Y1-y)*S+2*S; T=lambda c:[(X(a),Y(b)) for a,b in c]
    dr.polygon(T(outline()),fill="#1d4a36")
    for q in sorted(POUR[ly],key=lambda q:-Polygon(q.exterior).area):
        dr.polygon(T(q.exterior.coords),fill="#256046"); [dr.polygon(T(i.coords),fill="#1d4a36") for i in q.interiors]
    for t in R["tracks"]:
        if t[1]==ly: 
            q=LineString([t[2:4],t[4:6]]).buffer(HW); dr.polygon(T(q.exterior.coords),fill="#5fb58a")
    for v in R["vias"]:
        dr.polygon(T(Point(v[1],v[2]).buffer(VD/2).exterior.coords),fill="#5fb58a"); dr.polygon(T(Point(v[1],v[2]).buffer(VH/2).exterior.coords),fill="#0d1f17")
    for p in P:
        dr.polygon(T(capsule(p).exterior.coords),fill="#d9b45b"); dr.polygon(T(Point(p["hx"],p["hy"]).buffer(p["d"]/2).exterior.coords),fill="#f4f4f2")
    for l in (ST,SB)[ly]: dr.line(T(l),fill="white",width=3)
    return im
a,b=view(0),view(1); im=Image.new("RGB",(a.width,a.height*2+S*2),"#f4f4f2"); im.paste(a,(0,0)); im.paste(b,(0,a.height+S*2)); im.save("out/preview.png")
a.crop((0,0,a.width//2,a.height)).save("/tmp/pa.png"); a.crop((a.width//2,0,a.width,a.height)).save("/tmp/pb.png"); b.save("/tmp/pc.png")
