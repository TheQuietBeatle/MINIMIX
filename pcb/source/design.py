"""Mini Mix Desk PCB data. mm, x = 0 and y = 0 at the centre of the case, y up, seen from the top.
The wiring is read from spec.json, so the board cannot disagree with the wiring table."""
import json, math, os, sys
SPEC=json.load(open(sys.argv[1] if len(sys.argv)>1 and sys.argv[1].endswith('.json') else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','wiring','spec.json')))
X0,X1,Y0,Y1=-101.5,90.0,-17.0,21.5
CH=2.0  # corners cut off so the board clears the rounded inside corners of the case
BTN_Y,BTN_X=14.7,[-39.1+13*i for i in range(8)]
ENC=[(-35.2,-6.8),(-14.4,-6.8),(6.4,-6.8),(27.2,-6.8),(48.0,-6.8),(80.0,0.0)]
NOTCH_W,NOTCH_Y=7.8,19.7
def outline():
    p=[(X0,Y0+CH),(X0+CH,Y0),(X1-CH,Y0),(X1,Y0+CH),(X1,Y1-CH),(X1-CH,Y1)]
    for x in reversed(BTN_X):
        p+=[(x+NOTCH_W/2,Y1),(x+NOTCH_W/2,NOTCH_Y),(x-NOTCH_W/2,NOTCH_Y),(x-NOTCH_W/2,Y1)]
    return p+[(X0+CH,Y1),(X0,Y1-CH)]
# pad: (name, x, y, drill, w, h, ox, oy) round-ended pad w x h, its centre offset (ox,oy) from the hole
PACK={}
PACK["SW12"]=[("1",-2.5,-6.25,1.2,1.8,3.6,0,0),("2",2.5,-6.25,1.2,1.8,3.6,0,0)]
PACK["EC11"]=[("A",-2.5,-7.5,1.0,2,2,0,0),("C",0,-7.5,1.0,2,2,0,0),("B",2.5,-7.5,1.0,2,2,0,0),
              ("S2",-2.5,7,1.0,2,2,0,0),("S1",2.5,7,1.0,2,2,0,0),("MP1",-5.6,0,2.8,3.8,3.8,0,0),("MP2",5.6,0,2.8,3.8,3.8,0,0)]
PACK["DO35"]=[("A",-3.81,0,0.8,1.6,1.6,0,0),("K",3.81,0,0.8,1.6,1.6,0,0)]
TFT=["VCC","GND","CS","RESET","A0","SDA","SCK","LED"]
PACK["HDR8"]=[(p,0,8.89-2.54*i,1.0,1.7,1.7,0,0) for i,p in enumerate(TFT)]
PICO={1:"GP0",2:"GP1",3:"GND",4:"GP2",5:"GP3",6:"GP4",7:"GP5",8:"GND",9:"GP6",10:"GP7",11:"GP8",12:"GP9",13:"GND",14:"GP10",15:"GP11",
16:"GP12",17:"GP13",18:"GND",19:"GP14",20:"GP15",21:"GP16",22:"GP17",23:"GND",24:"GP18",25:"GP19",26:"GP20",27:"GP21",28:"GND",29:"GP22",
30:"RUN",31:"GP26",32:"GP27",33:"GND",34:"GP28",35:"ADC_VREF",36:"3V3",37:"3V3_EN",38:"GND",39:"VSYS",40:"VBUS"}
# The Pico W lies flat under the board, parts facing down, USB to the left. Seen from the top of
# this board that puts pins 1-20 along the back row, left to right, and 40-21 along the front row.
def pico_pads():
    r=[]
    for n in range(1,41):
        x=1.37+2.54*((n-1) if n<=20 else (40-n)); s=1 if n<=20 else -1
        r.append((str(n),x,s*8.89,1.02,1.7,3.4,0,s*0.85))
    return r
PACK["PICO_W"]=pico_pads()
PARTS={"U1":("PICO_W",X0,0.0,0),"TFT1":("HDR8",-46.5,0.0,0)}
for i,x in enumerate(BTN_X):
    PARTS[f"SW{i+1}"]=("SW12",x,BTN_Y,0); PARTS[f"D{i+1}"]=("DO35",x,4.4,0)
for i,(x,y) in enumerate(ENC): PARTS[f"ENC{i+1}"]=("EC11",x,y,0)
for i in range(5): PARTS[f"D{9+i}"]=("DO35",ENC[i][0]+10.4,ENC[i][1],90)
PARTS["D14"]=("DO35",ENC[5][0]-10.4,0.0,90)
LABEL={c["id"]:c["label"] for c in SPEC["components"]}
def rot(x,y,a):
    c,s=round(math.cos(math.radians(a))),round(math.sin(math.radians(a))); return x*c-y*s,x*s+y*c
def pads():
    out=[]
    for n,(pk,x,y,a) in PARTS.items():
        for (p,px,py,d,w,h,ox,oy) in PACK[pk]:
            hx,hy=rot(px,py,a); cx,cy=rot(px+ox,py+oy,a)
            if a%180: w,h=h,w
            out.append(dict(part=n,pad=p,hx=x+hx,hy=y+hy,cx=x+cx,cy=y+cy,d=d,w=w,h=h))
    return out
# nets, from the spec
par={}
def find(a):
    par.setdefault(a,a)
    while par[a]!=a: a=par[a]
    return a
for c in SPEC["connections"]: par[find(c["from"])]=find(c["to"])
NETS={}
for e in list(par): NETS.setdefault(find(e),[]).append(e)
named={}
for m in NETS.values():
    b=[e.split(".")[1] for e in m if e.startswith("BOARD.")]
    nm=[c["name"] for c in SPEC["connections"] if c.get("name") and (c["from"] in m)]
    if b and b[0] in("GND","3V3"): n=b[0]
    elif nm: n=nm[0]
    else: n="KEY_"+[e for e in m if e.startswith("D")][0].split(".")[0]
    assert n not in named,n
    s=[]
    for e in m:
        p,q=e.split(".")
        if p=="BOARD": s+=[("U1",str(k)) for k,v in PICO.items() if v==q]
        else: s.append((p,q))
    named[n]=sorted(set(s))
NETS=named
PADNET={pp:n for n,l in NETS.items() for pp in l}
# no copper: (layer or both, x0,y0,x1,y1)
KEEP=[("both",X0+42,-7.3,X0+51.3,7.3),     # Pico W antenna
      ("bot",X0,-7.6,X0+51.3,7.6)]          # bare test points on the back of the Pico W
