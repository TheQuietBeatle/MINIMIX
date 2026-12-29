// A small stand-in for Nuendo's side of the MIDI Remote API. It only knows the calls that
// Steinberg's API reference lists, so a misspelt name in the script fails here.
import fs from 'fs'
import vm from 'vm'

export function loadScript(file, reference) {
  const known = new Set(fs.readFileSync(reference, 'utf8').match(/\b(m[A-Z]\w+|[a-z]+[A-Z]\w*)\b/g))
  const strict = (o, what) => (Object.keys(o).forEach(k => { if (/^(m[A-Z]|make|get|set|bind|expect|detect|send)/.test(k) && !known.has(k)) throw Error(`the fake has a wrong name: ${k}`) }), new Proxy(o, {
    get(t, k) { if (typeof k === 'string' && !(k in t) && k !== 'then') throw Error(`${what} has no ${k}`); return t[k] },
    set(t, k, v) { if (!(k in t)) throw Error(`unknown member ${k}`); t[k] = v; return true },
  }))
  const nuendo = { toDesk: [], commands: [], idle: null, now: 0, sysex: null }
  const device = {}, mapping = {}
  const inputs = [], bindings = []
  let sv = 0
  const value = (kind) => {
    const x = strict({ id: sv++, kind, v: 0, mOnProcessValueChange: null, mOnDisplayValueChange: null, mOnTitleChange: null, mOnColorChange: null,
      setProcessValue(d, v) { if (d !== device) throw Error('needs the device'); push(x, v, true) },
      mMidiBinding: strict({ setInputPort() { return this }, bindToControlChange(ch, cc) {
        const b = { ch, cc, x, relative: false }
        if (inputs.some(i => i.ch === ch && i.cc === cc)) throw Error(`CC ${cc} on ${ch} used twice`)
        inputs.push(b); return strict({ setTypeRelativeTwosComplement() { b.relative = true; return this } }, 'cc') } }, 'mMidiBinding') }, 'surface value')
    return x
  }
  // host values
  const track = { name: 'Lead Vox', colour: [0.9, 0.5, 0.1], v: new Map() }
  nuendo.track = track
  const host = (name, show, v = 0, onoff = false) => strict({ host: name, show, v, onoff }, name)
  const hv = {}
  const H = (n, show, v, onoff) => (hv[n] = host(n, show, v, onoff))
  const flag = n => H(n, v => (v > 0.5 ? 'On' : 'Off'), 0, true)
  const db = r => v => v === 0 ? '-\u221E' : ((v - 0.5) * 2 * r).toFixed(1).replace('-', '\u2212')
  const hz = v => (20 * Math.pow(1000, v)).toFixed(1)
  const band = i => strict({ mGain: H(`eq${i}gain`, db(24), 0.5), mFreq: H(`eq${i}freq`, hz, 0.2 * i), mOn: flag(`eq${i}on`) }, 'band')
  const sends = [...Array(8).keys()].map(i => strict({ mLevel: H(`send${i}`, db(6), 0), mOn: flag(`send${i}on`) }, 'send'))
  const mixer = strict({
    mValue: strict({ mVolume: H('volume', db(30), 0.4), mPan: H('pan', v => v === 0.5 ? 'C' : (v < 0.5 ? 'L' : 'R') + Math.round(Math.abs(v - 0.5) * 200), 0.5),
      mMute: flag('mute'), mSolo: flag('solo'), mRecordEnable: flag('arm') }, 'mValue'),
    mPreFilter: strict({ mGain: H('pregain', db(48), 0.5), mLowCutFreq: H('lowcut', hz, 0.1), mLowCutOn: flag('lowcuton'), mHighCutFreq: H('highcut', hz, 0.9), mHighCutOn: flag('highcuton') }, 'mPreFilter'),
    mChannelEQ: strict({ mBand1: band(1), mBand2: band(2), mBand3: band(3), mBand4: band(4) }, 'mChannelEQ'),
    mSends: strict({ getByIndex: i => sends[i] }, 'mSends') }, 'mMixerChannel')
  const transport = strict({ mStart: flag('play'), mStop: flag('stop'), mRecord: flag('record'), mCycleActive: flag('loop') }, 'transport')
  const page = strict({
    mHostAccess: strict({ mTransport: strict({ mValue: transport }, 'mTransport'),
      mTrackSelection: strict({ mMixerChannel: mixer, mAction: strict({ mPrevTrack: { action: 'previous track' }, mNextTrack: { action: 'next track' } }, 'mAction') }, 'mTrackSelection') }, 'mHostAccess'),
    makeValueBinding(x, h) { if (!h || !h.host) throw Error('not a host value'); const b = { x, h, toggle: false }; bindings.push(b); return strict({ setTypeToggle() { b.toggle = true; return this } }, 'binding') },
    makeCommandBinding(x, a, b) { bindings.push({ x, command: a + '/' + b }) },
    makeActionBinding(x, a) { if (!a.action) throw Error('not an action'); bindings.push({ x, command: a.action }) } }, 'page')

  const follow = (x, h) => {
    const d = h.v - x.v; x.v = h.v
    x.mOnProcessValueChange?.(device, h.v, d)
    x.mOnDisplayValueChange?.(device, h.show(h.v), '')
  }
  const setHost = (h, v) => { h.v = Math.max(0, Math.min(1, v)); for (const b of bindings) if (b.h === h) follow(b.x, h) }
  const push = (x, v) => {
    const d = v - x.v; x.v = v; x.mOnProcessValueChange?.(device, v, d)
    for (const b of bindings.filter(b => b.x === x)) {
      if (b.command) { if (v > 0.5) { nuendo.commands.push(b.command) } }
      else if (b.toggle) { if (v > 0.5) setHost(b.h, b.h.v > 0.5 ? 0 : 1) }
      else setHost(b.h, v)
    }
  }
  const titles = () => { for (const x of new Set(bindings.map(b => b.x))) {
    // Bug seen in Cubase 12.0.60 and later: a value bound once gets no title or colour.
    if (bindings.filter(b => b.x === x && b.h === hv.volume).length < 2) continue
    x.mOnTitleChange?.(device, track.name, 'Volume'); x.mOnColorChange?.(device, ...track.colour, 1, true) } }

  const boxes = []
  const box = (x, y, w, h) => { for (const b of boxes) if (x < b[0] + b[2] && b[0] < x + w && y < b[1] + b[3] && b[1] < y + h) throw Error('surface parts overlap'); boxes.push([x, y, w, h]) }
  const input = strict({ mOnSysex: null }, 'input')
  const pair = strict({ expectInputNameContains() { return this }, expectOutputNameContains() { return this } }, 'pair')
  const driver = strict({
    mPorts: strict({ makeMidiInput: () => input, makeMidiOutput: () => strict({ sendMidi(d, bytes) {
      if (d !== device) throw Error('needs the device')
      if (bytes[0] !== 0xF0 || bytes[bytes.length - 1] !== 0xF7 || bytes.slice(1, -1).some(b => !Number.isInteger(b) || b < 0 || b > 127)) throw Error('bad message ' + bytes)
      if (bytes.length > 42) throw Error('too long'); nuendo.toDesk.push(bytes) } }, 'output') }, 'mPorts'),
    mSurface: strict({ makePushEncoder(...a) { box(...a); return strict({ mEncoderValue: value(), mPushValue: value() }, 'encoder') },
      makeButton(...a) { box(...a); return strict({ mSurfaceValue: value() }, 'button') }, makeCustomValueVariable(n) { if (typeof n !== 'string') throw Error('name'); return value() } }, 'mSurface'),
    mMapping: strict({ makePage: () => page }, 'mMapping'),
    makeDetectionUnit: () => strict({ detectPortPair: () => pair }, 'unit'), mOnActivate: null, mOnDeactivate: null, mOnIdle: null }, 'driver')
  const api = strict({ makeDeviceDriver: () => driver }, 'api')
  class FakeDate { getTime() { return nuendo.now } }
  vm.runInNewContext(fs.readFileSync(file, 'utf8'), { require: n => { if (n !== 'midiremote_api_v1') throw Error(n); return api }, Date: FakeDate })

  const refresh = () => { titles(); for (const b of bindings) if (b.h) follow(b.x, b.h) }
  Object.assign(nuendo, {
    hv, setHost, start() { refresh(); driver.mOnActivate(device); refresh() }, stop() { driver.mOnDeactivate(device) }, idle() { driver.mOnIdle(device) },
    select(name, colour, values = {}) { track.name = name; track.colour = colour; titles(); for (const k in values) setHost(hv[k], values[k]) },
    fromDesk(bytes) {
      if (bytes[0] === 0xF0) return input.mOnSysex(device, bytes)
      const b = inputs.find(i => i.ch === (bytes[0] & 15) && i.cc === bytes[1])
      if (!b) { nuendo.stray = (nuendo.stray || 0) + 1; return }
      if (b.relative) { const s = bytes[2] > 63 ? bytes[2] - 128 : bytes[2]; push(b.x, Math.max(0, Math.min(1, b.x.v + s / 127))) }
      else push(b.x, bytes[2] / 127)
    } })
  return nuendo
}
