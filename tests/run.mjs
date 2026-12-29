// Runs the firmware in MicroPython against a fake Pico W, then together with the Nuendo script.
// node tests/run.mjs <folder with core.py, midi.py, api_reference.txt> [folder for pictures]
// core.py and midi.py: micropython-lib, micropython/usb/usb-device and usb-device-midi.
// api_reference.txt: the text of Steinberg's MIDI Remote API reference page.
import fs from 'fs'
import path from 'path'
import { fileURLToPath } from 'url'
import { loadMicroPython } from '@micropython/micropython-webassembly-pyscript/micropython.mjs'
import { loadScript } from './fake_nuendo.mjs'

const here = path.dirname(fileURLToPath(import.meta.url)), root = path.dirname(here)
const libs = process.argv[2], pictures = process.argv[3]
const read = f => fs.readFileSync(f)
async function pico() {
  const mp = await loadMicroPython({ heapsize: 4 * 1024 * 1024 })
  for (const d of ['/lib', '/lib/usb', '/lib/usb/device', '/fw']) try { mp.FS.mkdir(d) } catch {}
  for (const d of ['/lib/usb', '/lib/usb/device']) mp.FS.writeFile(d + '/__init__.py', '')
  for (const f of ['core.py', 'midi.py']) mp.FS.writeFile('/lib/usb/device/' + f, read(path.join(libs, f)))
  for (const f of ['main.py', 'pins.py', 'st7735.py']) mp.FS.writeFile('/fw/' + f, read(path.join(root, 'firmware', f)))
  mp.runPython(read(path.join(here, 'fake_pico.py')).toString())
  return mp
}
let failed = 0, passed = 0
const eq = (name, a, b) => { a = JSON.stringify(a); b = JSON.stringify(b); if (a === b) { passed++; console.log('ok', name) } else { failed++; console.log('FAIL', name, a, b) } }

;(await pico()).runPython(read(path.join(here, 'test_plain.py')).toString())

const mp = await pico()
const nuendo = loadScript(path.join(root, 'nuendo/MiniMix/MiniMixDesk/MiniMix_MiniMixDesk.js'), path.join(libs, 'api_reference.txt'))
const py = code => mp.runPython(code)
const get = expr => { py(`import json\nopen('/fw/o','w').write(json.dumps(${expr}))`); return JSON.parse(new TextDecoder().decode(mp.FS.readFile('/fw/o'))) }
let connected = false
const packets = bytes => { const p = []; for (let i = 0; i < bytes.length; i += 3) { const r = bytes.slice(i, i + 3), last = i + 3 >= bytes.length; p.push([last ? 4 + r.length : 4, ...r, 0, 0].slice(0, 4)) } return p }
function pump(ms) {
  for (let t = 0; t < ms; t += 10) {
    nuendo.now += 10
    if (connected) nuendo.idle()
    const down = nuendo.toDesk.splice(0).flatMap(packets)
    if (down.length) py(down.map(p => `midi.on_midi_event(${p})`).join('\n'))
    py('run(10)')
    const up = get('midi.sent'); py('midi.sent.clear()')
    let sysex = []
    for (const [cin, ...b] of up) {
      if (cin === 0xB) { if (connected) nuendo.fromDesk(b) }
      else { sysex.push(...b.slice(0, cin === 4 ? 3 : cin - 4)); if (cin > 4) { if (connected) nuendo.fromDesk(sysex); sysex = [] } }
    }
  }
}
const press = name => { const n = typeof name === 'string' ? `'${name}'` : name; py(`key(${n},1)`); pump(30); py(`key(${n},0)`); pump(30) }
const picture = name => { if (pictures) { pump(300); fs.writeFileSync(path.join(pictures, name + '.raw'), Buffer.from(get('list(GR)'))) } }

nuendo.hv.eq1on.v = 1; nuendo.hv.mute.v = 1
pump(50); eq('plain until Nuendo answers', get('desk.nuendo'), false)
connected = true; nuendo.start(); pump(400)
eq('Nuendo mode', get('desk.nuendo'), true)
eq('track name', get('desk.track'), 'Lead Vox')
eq('labels', get('desk.labels'), [['VOL', 'PAN', 'SND1', 'GAIN', 'LOW'], ['LOW', 'LMID', 'HMID', 'HIGH', 'LCUT'], ['LOW', 'LMID', 'HMID', 'HIGH', 'HCUT'], ['SND1', 'SND2', 'SND3', 'SND4', 'SND5']])
eq('texts', get('desk.texts[0]'), ['-6.0', 'C', '-inf', '0.0', '0.0'])
eq('titles', get('desk.titles'), ['MIX', 'EQ', 'FREQ', 'SENDS'])
eq('eq band on, send off', get('desk.on[0]'), [true, true, false, true, true])
eq('mute lamp', get('desk.lamps'), [true, false, false, false, false, false])
picture('mix')
const v0 = nuendo.hv.volume.v
py('run(100);click(0)'); pump(60); eq('volume up one step', Math.round((nuendo.hv.volume.v - v0) * 127), 1)
eq('screen follows', get('desk.texts[0][0]'), nuendo.hv.volume.show(nuendo.hv.volume.v).replace('\u2212', '-'))
py('run(100);click(0,-1)'); pump(60); eq('volume back', Math.round((nuendo.hv.volume.v - v0) * 127), 0)
py('for _ in range(100): click(1)'); pump(200); eq('fast turn to the end', nuendo.hv.pan.v, 1)
press(1); eq('pan push centres', [nuendo.hv.pan.v, get('desk.texts[0][1]')], [0.5, 'C'])
press(2); eq('send push switches on', [nuendo.hv.send0on.v, get('desk.on[0][2]'), get('desk.on[3][0]')], [1, true, true])
press(2); eq('and off', [nuendo.hv.send0on.v, get('desk.on[0][2]')], [0, false])
press(0); eq('volume push arms', [nuendo.hv.arm.v, get('desk.lamps[2]')], [1, true])
for (const [k, h, l] of [['MUTE', 'mute', 0], ['SOLO', 'solo', 1], ['PLAY', 'play', 3], ['REC', 'record', 4], ['LOOP', 'loop', 5]]) {
  const was = nuendo.hv[h].v; press(k); eq(k, [nuendo.hv[h].v, get(`desk.lamps[${l}]`)], [1 - was, !was])
}
press('STOP'); eq('stop', nuendo.hv.stop.v, 1)
press('UNDO'); py('click(5)'); pump(60); py('click(5,-1)'); pump(60)
press('JOG PUSH'); py('click(5)'); pump(60); py('click(5,-1)'); pump(60)
eq('undo and jog', nuendo.commands, ['Edit/Undo', 'Transport/Nudge Cursor Right', 'Transport/Nudge Cursor Left', 'next track', 'previous track'])
press('PAGE'); py('run(100);click(1)'); pump(60); eq('page 2 moves EQ band 2', Math.round(nuendo.hv.eq2gain.v * 127 * 2), 129)
press(1); eq('page 2 push', nuendo.hv.eq2on.v, 1); nuendo.setHost(nuendo.hv.eq3gain, 0.8); pump(1200); picture('eq')
press('PAGE'); py('run(100);click(0)'); pump(60); eq('page 3 frequency', nuendo.hv.eq1freq.v > 0.2, true); pump(1000); picture('freq')
press('PAGE'); press(4); eq('page 4 send 5', nuendo.hv.send4on.v, 1); press('PAGE')
nuendo.select('Café Drums and Percussion', [0.1, 0.2, 0.7], { volume: 0 }); pump(100)
eq('long accented name', get('desk.track'), 'Cafe Drums and Percu'); eq('minus infinity', get('desk.texts[0][0]'), '-inf'); pump(1000); picture('long')
nuendo.select('قيثارة', [1, 1, 1]); pump(50); eq('Arabic name', get('desk.track'), '(name)')
nuendo.select('', [0, 0, 0]); pump(50); eq('nothing selected', get('desk.track'), 'No track')
nuendo.select('Bass', [0, 0, 0]); pump(50)
py('midi.opened=False'); pump(50); eq('cable out', get('desk.nuendo'), false)
py('midi.opened=True'); pump(200); eq('cable in again', get('[desk.nuendo,desk.track]'), [true, 'Bass'])
connected = false; pump(11000); eq('Nuendo crashed', get('desk.nuendo'), false)
connected = true; pump(3000); eq('Nuendo came back', get('[desk.nuendo,desk.track]'), [true, 'Bass'])
nuendo.stop(); connected = false; pump(100); eq('Nuendo closed', get('desk.nuendo'), false)
eq('no stray messages', nuendo.stray || 0, 0); eq('screen all drawn', get('len(desk.redraw)'), 0)
console.log(passed, 'passed,', failed, 'failed'); process.exit(failed ? 1 : 0)
