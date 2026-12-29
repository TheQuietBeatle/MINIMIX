from design import *
import subprocess
names=["GND"]+[n for n in NETS if n!="GND"]; idx={n:i+1 for i,n in enumerate(names)}
G=.2; ox,oy=-101.6,-17.0; W=round((X1-ox)/G)+1; H=round((Y1-oy)/G)+1
L=[f"{ox} {oy} {W} {H} {len(names)}"]; P=pads(); L.append(str(len(P))); k=1000
for p in P:
    n=PADNET.get((p["part"],p["pad"])); 
    if n is None: k+=1
    r=min(p["w"],p["h"])/2; dx,dy=p["w"]/2-r,p["h"]/2-r
    # order so the end nearest the hole comes first
    L.append(f'{idx[n] if n else k} {p["cx"]-dx:.4f} {p["cy"]-dy:.4f} {p["cx"]+dx:.4f} {p["cy"]+dy:.4f} {r}')
L.append(str(len(KEEP)))
for l,a,b,c,d in KEEP: L.append(f'{dict(top=0,bot=1,both=2)[l]} {a} {b} {c} {d}')
o=outline(); L.append(str(len(o)))
for a,b in zip(o,o[1:]+o[:1]): L.append(f"{a[0]} {a[1]} {b[0]} {b[1]}")
r=subprocess.run(["./router"],input="\n".join(L),text=True,capture_output=True,timeout=110); print(r.stderr[-300:])
r.check_returncode()
segs={}; vias=set()
for l in r.stdout.splitlines():
    n,ly,a,b,c,d=l.split(); n=names[int(n)-1]; a,b,c,d=map(float,(a,b,c,d))
    if ly=="2": vias.add((n,a,b))
    else: segs.setdefault((n,int(ly)),[]).append(((a,b),(c,d)))
# join straight runs, but keep a break at every pad, via and junction so editors see the joints
key=lambda q:(round((q[0]-ox)/G),round((q[1]-oy)/G))
anch={}
for p in P:
    n=PADNET.get((p["part"],p["pad"]))
    r=min(p["w"],p["h"])/2; dx,dy=p["w"]/2-r,p["h"]/2-r
    for q in((p["cx"]-dx,p["cy"]-dy),(p["cx"]+dx,p["cy"]+dy)): 
        for e in(-.001,.001):
            for g in(-.001,.001): anch[(n,key((q[0]+e,q[1]+g)))]=(p["hx"],p["hy"])
tr=[]; stubs=set()
for (n,ly),s in segs.items():
    s={tuple(sorted((key(a),key(b)))) for a,b in s}
    dirs={}
    for a,b in s:
        d=(b[0]-a[0],b[1]-a[1])
        dirs.setdefault(a,[]).append(d); dirs.setdefault(b,[]).append(d)
    vk={key(v[1:]) for v in vias if v[0]==n}
    stop={q for q,d in dirs.items() if len(d)!=2 or d[0]!=d[1] or q in vk or (n,q) in anch}
    nxt={}
    for a,b in s: nxt[(a,(b[0]-a[0],b[1]-a[1]))]=b
    pt=lambda q:(round(ox+q[0]*G,4),round(oy+q[1]*G,4))
    for (a,d),b in nxt.items():
        if a not in stop: continue
        while b not in stop: b=nxt[(b,d)]
        tr.append((n,ly,*pt(a),*pt(b)))
    for q in stop:
        if (n,q) in anch and pt(q)!=anch[(n,q)]: stubs.add((n,ly,*pt(q),*anch[(n,q)]))
tr+=sorted(stubs)
# short stubs from the grid to the exact pad centre
json.dump(dict(tracks=tr,vias=sorted(vias)),open("routes.json","w"))
print(len(tr),"tracks",len(vias),"vias")
