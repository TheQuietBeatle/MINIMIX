"""Mini Mix Desk: linked EAGLE 9 schematic and routed board for Fusion Electronics, from design.py and routes.json"""
from design import *
from xml.sax.saxutils import escape
G = 2.54
def f(v):
    return f"{v:.4f}".rstrip("0").rstrip(".") if abs(v) > 1e-9 else "0"
symbols, packages, devicesets = {}, {}, {}
PINPOS, PKG = {}, {}   # PKG[name] = {"pads": [(name,x,y,dia_or_dx,dy,kind)], "body": (x0,y0,x1,y1)}


def make_symbol(name, left, right, width=None):
    n = max(len(left), len(right), 1)
    longest = max([len(p.split("@")[0]) for p in left + right] + [4])
    w = width or max(10.16, round((longest * 1.27 * 2 + 5.08) / G) * G)
    x0, x1 = round(-w / 2 / G) * G, round(w / 2 / G) * G
    h = (n + 1) * G
    ytop = round(h / 2 / G) * G
    ybot = ytop - h
    s = [f'<symbol name="{name}">']
    for a, b, c, d in [(x0, ytop, x1, ytop), (x1, ytop, x1, ybot), (x1, ybot, x0, ybot), (x0, ybot, x0, ytop)]:
        s.append(f'<wire x1="{f(a)}" y1="{f(b)}" x2="{f(c)}" y2="{f(d)}" width="0.254" layer="94"/>')
    s.append(f'<text x="{f(x0)}" y="{f(ytop + 1.27)}" size="1.778" layer="95">&gt;NAME</text>')
    s.append(f'<text x="{f(x0)}" y="{f(ybot - 2.54)}" size="1.778" layer="96">&gt;VALUE</text>')
    pos = {}
    for i, p in enumerate(left):
        y = ytop - (i + 1) * G
        s.append(f'<pin name="{escape(p)}" x="{f(x0 - G)}" y="{f(y)}" length="short" rot="R0"/>')
        pos[p] = (x0 - G, y, "L")
    for i, p in enumerate(right):
        y = ytop - (i + 1) * G
        s.append(f'<pin name="{escape(p)}" x="{f(x1 + G)}" y="{f(y)}" length="short" rot="R180"/>')
        pos[p] = (x1 + G, y, "R")
    s.append("</symbol>")
    symbols[name] = "\n".join(s)
    PINPOS[name] = pos


def rect_wires(x0, y0, x1, y1, layer, width=0.127):
    return "".join(
        f'<wire x1="{f(a)}" y1="{f(b)}" x2="{f(c)}" y2="{f(d)}" width="{width}" layer="{layer}"/>'
        for a, b, c, d in [(x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)])


def make_package(name, pads, body, desc="", holes=(), mill=None, docu=None):
    """pads: (name, x, y, drill) for THT or (name, x, y, dx, dy, 'smd')."""
    xml, plist = [], []
    for p in pads:
        if len(p) == 6:
            n, x, y, dx, dy, _ = p
            xml.append(f'<smd name="{n}" x="{f(x)}" y="{f(y)}" dx="{f(dx)}" dy="{f(dy)}" layer="1"/>')
            plist.append((n, x, y, dx, dy, "smd"))
        else:
            n, x, y, drill = p[:4]
            shape = p[4] if len(p) > 4 else "round"
            dia = round(drill + 0.7, 3)
            xml.append(f'<pad name="{n}" x="{f(x)}" y="{f(y)}" drill="{f(drill)}" diameter="{f(dia)}" shape="{shape}"/>')
            plist.append((n, x, y, dia, dia, "tht"))
    for hx, hy, d in holes:
        xml.append(f'<hole x="{f(hx)}" y="{f(hy)}" drill="{f(d)}"/>')
        plist.append(("hole", hx, hy, d + 0.4, d + 0.4, "hole"))
    if mill:
        xml.append(rect_wires(*mill, layer=46, width=0))
    xml.append(rect_wires(*body, layer=21))
    if docu:
        xml.append(rect_wires(*docu, layer=51))
    xml.append(f'<text x="{f(body[0])}" y="{f(body[3] + 0.5)}" size="1.016" layer="25">&gt;NAME</text>')
    packages[name] = f'<package name="{name}"><description>{escape(desc)}</description>{"".join(xml)}</package>'
    PKG[name] = {"pads": plist, "body": body, "docu": docu, "mill": mill}


def header(name, n, desc=""):
    make_package(name, [(str(i + 1), 0, -i * G, 1.0, "square" if i == 0 else "round") for i in range(n)],
                 (-1.27, -(n - 1) * G - 1.27, 1.27, 1.27), desc)


def make_device(name, symbol, package, connects, prefix):
    c = "".join(f'<connect gate="G$1" pin="{escape(p)}" pad="{escape(q)}"/>' for p, q in connects.items())
    devicesets[name] = dict(symbol=symbol, package=package, xml=(
        f'<deviceset name="{name}" prefix="{prefix}"><gates><gate name="G$1" symbol="{symbol}" x="0" y="0"/></gates>'
        f'<devices><device name="" package="{package}"><connects>{c}</connects>'
        f'<technologies><technology name=""/></technologies></device></devices></deviceset>'), connects=connects)



SHAPE={}
def pack(name,body,desc):
    x=[]
    for (n,px,py,d,w,h,ox,oy) in PACK[name]:
        if w==h: a=f'diameter="{f(w)}" shape="round"'
        elif oy: a=f'diameter="{f(w)}" shape="offset" rot="{"R90" if oy>0 else "R270"}"'
        else: a=f'diameter="{f(w)}" shape="long" rot="R90"'
        x.append(f'<pad name="{n}" x="{f(px)}" y="{f(py)}" drill="{f(d)}" {a}/>')
    x.append(rect_wires(*body,layer=51 if name!="DO35" else 21))
    if name=="DO35": x.append('<wire x1="1.4" y1="-0.9" x2="1.4" y2="0.9" width="0.3" layer="21"/>')
    x.append(f'<text x="{f(body[0])}" y="{f(body[3]+.3)}" size="1" layer="25">&gt;NAME</text>')
    packages[name]=f'<package name="{name}"><description>{escape(desc)}</description>{"".join(x)}</package>'
pack("PICO_W",(0,-10.5,51,10.5),"Raspberry Pi Pico W, flat UNDER the board, parts facing down, USB at x = 0. Drawn as seen from the top of the board.")
pack("HDR8",(-1.27,-10.2,1.27,10.2),"8 wires to the 1.8 inch ST7735 screen")
pack("SW12",(-6,-6,6,6),"12 x 12 mm push button. Only the two front legs are soldered, the back legs sit in the notch.")
pack("EC11",(-6,-6,6,6),"EC11 encoder with push switch")
pack("DO35",(-2,-.9,2,.9),"1N4148, stripe = K")
pn=lambda k:PICO[k]+("@%d"%k if list(PICO.values()).count(PICO[k])>1 else "")
make_symbol("PICO_W",[pn(k) for k in range(1,21)],[pn(k) for k in range(40,20,-1)],width=20.32)
make_device("PICO-W","PICO_W","PICO_W",{pn(k):str(k) for k in PICO},"U")
make_symbol("TFT",TFT,[],width=12.7); make_device("SCREEN-ST7735","TFT","HDR8",{p:p for p in TFT},"J")
make_symbol("SWITCH",["1"],["2"],width=5.08); make_device("BUTTON-12MM","SWITCH","SW12",{"1":"1","2":"2"},"SW")
make_symbol("DIODE",["A"],["K"],width=5.08); make_device("1N4148","DIODE","DO35",{"A":"A","K":"K"},"D")
make_symbol("ENCODER",["A","C","B"],["S1","S2"],width=7.62); make_device("EC11","ENCODER","EC11",{p:p for p in("A","C","B","S1","S2")},"ENC")
DS={"PICO_W":"PICO-W","HDR8":"SCREEN-ST7735","SW12":"BUTTON-12MM","DO35":"1N4148","EC11":"EC11"}
parts={}
def sch(n):
    k=int("".join(c for c in n if c.isdigit()))-1
    if n=="U1": return 0,0
    if n=="TFT1": return -63.5,0
    if n[0]=="S": return 63.5+(k%4)*43.18,45.72-(k//4)*17.78
    if n[0]=="E": return 63.5+(k%3)*50.8,-10.16-(k//3)*22.86
    return (83.82+(k%4)*43.18,45.72-(k//4)*17.78) if k<8 else (86.36+((k-8)%3)*50.8,-10.16-((k-8)//3)*22.86)
for n,(pk,x,y,a) in PARTS.items():
    sx,sy=sch(n); parts[n]=dict(ds=DS[pk],value="1N4148" if pk=="DO35" else LABEL.get(n,"Raspberry Pi Pico W"),sx=round(sx/G)*G,sy=round(sy/G)*G,bx=x,by=y,rot=f"R{a}")
nets={n:[(p,next(pin for pin,pad in devicesets[parts[p]["ds"]]["connects"].items() if pad==q)) for p,q in l] for n,l in NETS.items()}
POWER = {"GND", "3V3"}

# ------------------------------------------------------------------ shared XML bits
LAYERS = [(1, "Top", 4), (16, "Bottom", 1), (17, "Pads", 2), (18, "Vias", 2), (19, "Unrouted", 6),
          (20, "Dimension", 15), (21, "tPlace", 7), (22, "bPlace", 7), (23, "tOrigins", 15), (24, "bOrigins", 15),
          (25, "tNames", 7), (26, "bNames", 7), (27, "tValues", 7), (28, "bValues", 7), (29, "tStop", 7),
          (30, "bStop", 7), (31, "tCream", 7), (32, "bCream", 7), (35, "tGlue", 7), (36, "bGlue", 7),
          (39, "tKeepout", 4), (40, "bKeepout", 1), (41, "tRestrict", 4), (42, "bRestrict", 1), (43, "vRestrict", 2),
          (44, "Drills", 7), (45, "Holes", 7), (46, "Milling", 3), (47, "Measures", 7), (48, "Document", 7),
          (49, "Reference", 7), (51, "tDocu", 7), (52, "bDocu", 7), (90, "Modules", 5), (91, "Nets", 2),
          (92, "Busses", 1), (93, "Pins", 2), (94, "Symbols", 4), (95, "Names", 7), (96, "Values", 7),
          (97, "Info", 7), (98, "Guide", 6)]
layers = "".join(f'<layer number="{n}" name="{nm}" color="{c}" fill="1" visible="yes" active="yes"/>'
                 for n, nm, c in LAYERS)
classes = ('<classes><class number="0" name="default" width="0.25" drill="0.4"/>'
           '<class number="1" name="power" width="0.25" drill="0.4"/></classes>')
HEAD = ('<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE eagle SYSTEM "eagle.dtd">\n<eagle version="9.6.2">\n<drawing>\n'
        '<settings><setting alwaysvectorfont="no"/><setting verticaltext="up"/></settings>\n'
        '<grid distance="0.1" unitdist="inch" unit="inch" style="lines" multiple="1" display="no" altdistance="0.01" '
        f'altunitdist="inch" altunit="inch"/>\n<layers>{layers}</layers>\n')
lib_full = ('<library name="minimixdesk"><description>Mini Mix Desk parts (generated)</description>'
            f'<packages>{"".join(packages.values())}</packages>'
            f'<symbols>{"".join(symbols.values())}</symbols>'
            f'<devicesets>{"".join(d["xml"] for d in devicesets.values())}</devicesets></library>')
lib_pkgs = f'<library name="minimixdesk"><packages>{"".join(packages.values())}</packages></library>'

# ---------------------------------------------------------------- schematic
def pin_xy(pname, pin):
    p = parts[pname]
    px, py, side = PINPOS[devicesets[p["ds"]]["symbol"]][pin]
    return p["sx"] + px, p["sy"] + py, side


net_xml = []
for net, members in nets.items():
    segs = []
    for p, pin in members:
        x, y, side = pin_xy(p, pin)
        x2 = x - G if side == "L" else x + G
        rot = ' rot="R180"' if side == "L" else ""
        segs.append(f'<segment><pinref part="{p}" gate="G$1" pin="{escape(pin)}"/>'
                    f'<wire x1="{f(x)}" y1="{f(y)}" x2="{f(x2)}" y2="{f(y)}" width="0.1524" layer="91"/>'
                    f'<label x="{f(x2)}" y="{f(y)}" size="1.27" layer="95"{rot}/></segment>')
    cls = 1 if net in POWER else 0
    net_xml.append(f'<net name="{escape(net)}" class="{cls}">{"".join(segs)}</net>')

notes=[(-76,76,3.8,"MINI MIX DESK - Pico W, 8 buttons, 5 knobs, jog dial, 1.8 inch screen"),
 (-76,70,1.8,"Same wiring as wiring.md. Each switch: row wire - switch - diode anode, diode stripe - column wire."),
 (-76,66,1.8,"USB powered through the Pico W. Everything runs at 3.3 V.")]
plain="".join(f'<text x="{f(x)}" y="{f(y)}" size="{s}" layer="97">{escape(t)}</text>' for x,y,s,t in notes)
instances="".join(f'<instance part="{n}" gate="G$1" x="{f(p["sx"])}" y="{f(p["sy"])}"/>' for n,p in parts.items())
parts_xml="".join(f'<part name="{n}" library="minimixdesk" deviceset="{p["ds"]}" device="" value="{escape(p["value"])}"/>' for n,p in parts.items())
open("out/MiniMixDesk.sch","w").write(HEAD+'<schematic xreflabel="%F%N/%S.%C%R" xrefpart="/%S.%C%R">\n'
 f'<libraries>{lib_full}</libraries>\n<attributes/>\n<variantdefs/>\n{classes}\n<parts>{parts_xml}</parts>\n'
 f'<sheets><sheet><plain>{plain}</plain><instances>{instances}</instances><busses/><nets>{"".join(net_xml)}</nets></sheet></sheets>\n</schematic>\n</drawing>\n</eagle>\n')
R=json.load(open("routes.json")); silk=json.load(open("silk.json"))
o=outline(); ol="".join(f'<wire x1="{f(a[0])}" y1="{f(a[1])}" x2="{f(b[0])}" y2="{f(b[1])}" width="0" layer="20"/>' for a,b in zip(o,o[1:]+o[:1]))
for k,ly in(("ST",21),("SB",22)):
    for l in silk[k]: ol+="".join(f'<wire x1="{f(a[0])}" y1="{f(a[1])}" x2="{f(b[0])}" y2="{f(b[1])}" width="0.15" layer="{ly}"/>' for a,b in zip(l,l[1:]))
for l,a,b,c,d in KEEP:
    for q in {"both":(41,42),"top":(41,),"bot":(42,)}[l]: ol+=f'<rectangle x1="{f(a)}" y1="{f(b)}" x2="{f(c)}" y2="{f(d)}" layer="{q}"/>'
elements="".join(f'<element name="{n}" library="minimixdesk" package="{devicesets[p["ds"]]["package"]}" value="{escape(p["value"])}" x="{f(p["bx"])}" y="{f(p["by"])}"'+(f' rot="{p["rot"]}"' if p["rot"]!="R0" else "")+"/>" for n,p in parts.items())
sig=[]
for n,l in NETS.items():
    s="".join(f'<contactref element="{p}" pad="{q}"/>' for p,q in l)
    s+="".join(f'<wire x1="{f(t[2])}" y1="{f(t[3])}" x2="{f(t[4])}" y2="{f(t[5])}" width="0.3" layer="{(1,16)[t[1]]}"/>' for t in R["tracks"] if t[0]==n)
    s+="".join(f'<via x="{f(v[1])}" y="{f(v[2])}" extent="1-16" drill="0.4" diameter="0.8"/>' for v in R["vias"] if v[0]==n)
    if n=="GND":
        for ly in(1,16): s+=f'<polygon width="0.25" layer="{ly}" isolate="0.3">'+"".join(f'<vertex x="{x}" y="{y}"/>' for x,y in((X0+.6,Y0+.6),(X1-.6,Y0+.6),(X1-.6,Y1-.6),(X0+.6,Y1-.6)))+'</polygon>'
    sig.append(f'<signal name="{n}" class="{1 if n in POWER else 0}">{s}</signal>')
open("out/MiniMixDesk.brd","w").write(HEAD+f'<board>\n<plain>{ol}</plain>\n<libraries>{lib_pkgs}</libraries>\n<attributes/>\n<variantdefs/>\n{classes}\n<elements>{elements}</elements>\n<signals>{"".join(sig)}</signals>\n</board>\n</drawing>\n</eagle>\n')
print(len(parts),"parts",len(nets),"nets")
