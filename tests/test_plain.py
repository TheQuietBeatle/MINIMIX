"""Plain MIDI mode, without the Nuendo script."""
ok=0
def eq(n,a,b):
    global ok
    if a!=b: print("FAIL",n,a,b)
    else: ok+=1; print("ok",n)
run(20); eq("asks Nuendo at start",midi.sent[:],[(4,0xF0,0x7D,0x4D),(7,0x44,0x10,0xF7)]); midi.sent.clear()
run(100);click(0); run(50); eq("one click right",out(),[(0,20,101)])
click(0,-1); run(50); eq("one click left",out(),[(0,20,100)])
click(1,bounce=True); run(50); eq("bouncy click",out(),[(0,21,65)])
click(1,-1,drop=True); run(50); eq("missed edge",out(),[(0,21,64)])
click(1); run(50); eq("then normal",out(),[(0,21,65)])
for _ in range(60): click(2)
run(20); eq("fast turn reaches 127 and stops",desk.values[0][2],127); eq("last sent is 127",out()[-1],(0,22,127))
click(2); run(50); eq("no message past the end",out(),[])
key("MUTE",1);key("SOLO",1);key("PLAY",1); run(50); eq("three together",sorted(out()),[(0,102,127),(0,103,127),(0,105,127)])
for k in("MUTE","SOLO","PLAY"): key(k,0)
run(50); eq("releases",sorted(out()),[(0,102,0),(0,103,0),(0,105,0)])
for k in ("UNDO","STOP","REC","LOOP","JOG PUSH"): 
    key(k,1);run(30);key(k,0);run(30); eq(k,out(),[(0,main.BUTTON_CC[k],127),(0,main.BUTTON_CC[k],0)])
before=[list(v) for v in desk.values]
key("PAGE",1);run(30);key("PAGE",0);run(30); click(4); run(50); eq("page 2 channel",out(),[(1,24,65)])
for _ in range(3): key("PAGE",1);run(30);key("PAGE",0);run(30)
eq("back to page 1",(desk.page,desk.values[0]),(0,before[0])); eq("page silent",out(),[])
key(2,1);run(30);key(2,0);run(30); eq("push resets send",out(),[(0,22,0)])
click(5,-1);run(50);eq("jog left",out(),[(0,110,127)]); click(5);run(50);eq("jog right",out(),[(0,110,1)])
midi.on_midi_event(0xB,0xB0,20,33); eq("feedback",(desk.values[0][0],out()),(33,[])); run(20)
click(0);midi.on_midi_event(0xB,0xB0,20,5); eq("feedback paused",desk.values[0][0],34)
run(400); out(); midi.on_midi_event(0xB,0xB3,24,9); eq("feedback page 4",desk.values[3][4],9)
midi.hold=True
for i in range(30): key("PLAY",1);run(12);key("PLAY",0);run(12)
midi.hold=False; midi._tx_xfer(); run(40); key("STOP",1); run(20); key("STOP",0); run(20)
o=out(); eq("busy USB keeps every press",[x for x in o if x[1]==105],[(0,105,127),(0,105,0)]*30)
midi.opened=False; click(0); run(50); midi.opened=True; run(50); eq("offline drops",len(midi.sent),2); midi.sent.clear()
key("LOOP",1);run(40);key("LOOP",0); click(1); run(100); eq("screen all drawn",desk.redraw,set())
Pin.keys.add((21,14)); eq("page held at boot",desk.matrix.raw(0,2),True)
print(ok,'passed')
