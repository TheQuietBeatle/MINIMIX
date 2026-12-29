"""Stands in for the Pico W: pins, screen, clock and USB."""
import sys, time
# ---- fake Pico ----
class M: pass
class Pin:
    IN=0;OUT=1;OPEN_DRAIN=2;PULL_UP=1;IRQ_RISING=8;IRQ_FALLING=4
    reg={}; level={}; keys=set()  # keys: (row gpio, col gpio) closed
    def __new__(cls,n,mode=None,pull=None,value=None):
        p=cls.reg.get(n)
        if p is None: p=object.__new__(cls); cls.reg[n]=p; p.h=None; p.v=1
        return p
    def __init__(s,n,mode=None,pull=None,value=None):
        s.n=n
        if mode is not None: s.mode=mode
        if value is not None: s.v=value
    def __call__(s,v=None):
        if v is not None: s.v=v; return
        if s.mode==Pin.IN:
            for r,c in Pin.keys:
                if r==s.n and Pin.reg[c].v==0: return 0
            return Pin.level.get(s.n,1)
        return s.v
    def irq(s,handler,trigger,hard): assert hard; s.h=handler
def drive(n,v):
    if Pin.level.get(n,1)!=v:
        Pin.level[n]=v; p=Pin.reg[n]; p.h(p)
class SPI:
    log=[]
    def __init__(s,i,baudrate,sck,mosi): assert (i,sck.n,mosi.n)==(0,18,19)
    def write(s,b):
        dc=Pin.reg[16].v; assert Pin.reg[17].v==0
        if not dc: s.cmd=b[0]
        elif s.cmd==0x2B: s.y=(b[1],b[3])
        elif s.cmd==0x2C:
            assert len(b)==160*2*(s.y[1]-s.y[0]+1); GR[s.y[0]*320:(s.y[1]+1)*320]=b
GR=bytearray(160*128*2)
m=M(); m.Pin=Pin; m.SPI=SPI; m.disable_irq=lambda:0; m.enable_irq=lambda x:None
m.USBDevice=M(); m.mem32=None
sys.modules['machine']=m
clock=[0]
class T:
    ticks_ms=staticmethod(lambda:clock[0]); ticks_diff=staticmethod(lambda a,b:a-b)
    sleep_ms=staticmethod(lambda n:None); sleep_us=staticmethod(lambda n:None)
sys.modules['time']=T
sys.path.insert(0,'/lib'); sys.path.insert(0,'/fw')
import main
from usb.device.midi import MIDIInterface   # the real library file
class Midi(MIDIInterface):
    opened=True; hold=False; sent=[]
    def is_open(s): return s.opened
    def xfer_pending(s,e): return s.hold
    def submit_xfer(s,ep,data,cb):
        d=bytes(data); s.sent+= [tuple(d[i:i+4]) for i in range(0,len(d),4)]; cb(ep,0,len(d))
desk=main.make_desk()
class D(Midi):
    def on_control_change(s,ch,c,v): desk.received(ch,c,v)
    def on_midi_event(s,cin,a,b,c):
        if 4<=cin<=7: desk.sysex_part(cin,a,b,c)
        else: super().on_midi_event(cin,a,b,c)
midi=D(rxlen=64,txlen=64); desk.midi=midi
def run(ms):
    for _ in range(ms): clock[0]+=1; desk.step()
def out():
    r=[(x[1]&15,x[2],x[3]) for x in midi.sent]; assert all(x[0]==0xB and x[1]>>4==0xB for x in midi.sent); midi.sent.clear(); return r
PAIR=[(0,1),(2,3),(4,5),(6,7),(8,9),(10,11)]
def click(k,d=1,bounce=False,drop=False):
    a,b=PAIR[k]; x,y=(b,a) if d>0 else (a,b)
    # order such that right = +1 in the table
    for i,(p,v) in enumerate(((x,0),(y,0),(x,1),(y,1))):
        if bounce: drive(p,v);drive(p,1-v)
        if drop and i==1: Pin.level[p]=v; continue
        drive(p,v); run(1)
def key(name,on):
    for r,row in enumerate(main.KEYS):
        for c,k in enumerate(row):
            if k==name:
                e=((21,22,26,27)[r],(12,13,14,15)[c]); Pin.keys.add(e) if on else Pin.keys.discard(e)
