/*
 * Mini Mix Desk: MIDI Remote script for Nuendo and Cubase 13 or newer.
 *
 * The five knobs work on the selected track. The desk's screen shows the
 * track's real name, colour and values, because this script sends them back.
 *
 * Install: see README.md. Written for the ES5 JavaScript that MIDI Remote uses.
 */
var midiremote_api = require('midiremote_api_v1')

// ---- What the knobs do -------------------------------------------------------
// Four pages of five knobs. Change the lines here to change the desk; the names
// (4 letters at most) are sent to the screen, so the firmware stays the same.
// knob draws its bar from the left, around draws it from the middle.
// push: toggle(x) switches x on and off and dims the value on the screen when it
//       is off; centre() puts the knob in the middle; arm(x) switches x only.
function makePages(track) {
    var v = track.mValue
    var pre = track.mPreFilter
    var eq = track.mChannelEQ
    function send(i) {
        var slot = track.mSends.getByIndex(i)
        return knob('SND' + (i + 1), slot.mLevel, toggle(slot.mOn))
    }
    return [
        { title: 'MIX', knobs: [
            knob('VOL', v.mVolume, arm(v.mRecordEnable)),
            around('PAN', v.mPan, centre()),
            send(0),
            around('GAIN', pre.mGain, centre()),
            around('LOW', eq.mBand1.mGain, toggle(eq.mBand1.mOn))
        ] },
        { title: 'EQ', knobs: [
            around('LOW', eq.mBand1.mGain, toggle(eq.mBand1.mOn)),
            around('LMID', eq.mBand2.mGain, toggle(eq.mBand2.mOn)),
            around('HMID', eq.mBand3.mGain, toggle(eq.mBand3.mOn)),
            around('HIGH', eq.mBand4.mGain, toggle(eq.mBand4.mOn)),
            knob('LCUT', pre.mLowCutFreq, toggle(pre.mLowCutOn))
        ] },
        { title: 'FREQ', knobs: [
            knob('LOW', eq.mBand1.mFreq, toggle(eq.mBand1.mOn)),
            knob('LMID', eq.mBand2.mFreq, toggle(eq.mBand2.mOn)),
            knob('HMID', eq.mBand3.mFreq, toggle(eq.mBand3.mOn)),
            knob('HIGH', eq.mBand4.mFreq, toggle(eq.mBand4.mOn)),
            knob('HCUT', pre.mHighCutFreq, toggle(pre.mHighCutOn))
        ] },
        { title: 'SENDS', knobs: [send(0), send(1), send(2), send(3), send(4)] }
    ]
}

function knob(label, value, push) { return { label: label, value: value, push: push, fromMiddle: 0 } }
function around(label, value, push) { return { label: label, value: value, push: push, fromMiddle: 1 } }
function toggle(value) { return { type: 'toggle', value: value } }
function arm(value) { return { type: 'arm', value: value } }
function centre() { return { type: 'centre' } }

// ---- Messages shared with the firmware (main.py) -------------------------------
// Desk to Nuendo, control changes. Knobs and pushes use channel = page.
var CC_KNOB = 30 // 30-34, relative
var CC_PUSH = 40 // 40-44
var CC_MUTE = 102, CC_SOLO = 103, CC_UNDO = 104, CC_PLAY = 105
var CC_STOP = 106, CC_REC = 107, CC_LOOP = 108
var CC_CURSOR_RIGHT = 111, CC_CURSOR_LEFT = 112, CC_TRACK_NEXT = 113, CC_TRACK_PREV = 114

// Nuendo to desk, short system exclusive messages: F0 7D 4D 44 command ... F7.
// 7D is the number set aside for private use.
var HEAD = [0xF0, 0x7D, 0x4D, 0x44]
var START = 1, END = 2, PING = 3, NAME = 4, COLOUR = 5, LEVEL = 6, TEXT = 7
var ON = 8, LAMP = 9, TITLE = 10, LABEL = 11
var REFRESH = 16 // the only one that comes from the desk
var VERSION = 1
var PING_MS = 2000

// ---- The device ----------------------------------------------------------------
var driver = midiremote_api.makeDeviceDriver('MiniMix', 'MiniMixDesk', 'Mini Mix Desk project')
var midiInput = driver.mPorts.makeMidiInput()
var midiOutput = driver.mPorts.makeMidiOutput()

// The second name is MicroPython's standard one: Windows can remember it from
// before the new firmware was put on.
var PORT_NAMES = ['Mini Mix Desk', 'Board in FS mode']
for (var n = 0; n < PORT_NAMES.length; n++) {
    driver.makeDetectionUnit().detectPortPair(midiInput, midiOutput)
        .expectInputNameContains(PORT_NAMES[n])
        .expectOutputNameContains(PORT_NAMES[n])
}

// ---- Sending to the screen -------------------------------------------------------
// Everything is kept here, so it can be sent again when the desk asks.
var shown = {}
var order = []
var active = false
var lastPing = 0

function transmit(device, body) {
    midiOutput.sendMidi(device, HEAD.concat(body, [0xF7]))
}

// The first idLength bytes say what the message is about, the rest is its value.
function show(device, body, idLength) {
    var id = body.slice(0, idLength).join(' ')
    var text = body.join(' ')
    if (shown[id] === undefined) order.push(id)
    else if (shown[id].text === text) return
    shown[id] = { text: text, body: body }
    if (active) transmit(device, body)
}

function sendAll(device) {
    transmit(device, [START, VERSION])
    for (var i = 0; i < order.length; i++) transmit(device, shown[order[i]].body)
}

function clamp7(x) { return Math.max(0, Math.min(127, Math.round(x * 127))) }

// The screen's font has only plain English characters.
function toBytes(text, limit) {
    var s = String(text)
    if (s.normalize) s = s.normalize('NFD')
    var bytes = []
    for (var i = 0; i < s.length && bytes.length < limit; i++) {
        var c = s.charCodeAt(i)
        if (c >= 0x20 && c < 0x7F) bytes.push(c)
        else if (c === 0x221E) bytes.push(0x69, 0x6E, 0x66) // infinity: inf
        else if (c === 0x2212 || c === 0x2013 || c === 0x2014) bytes.push(0x2D)
        else if (c === 0xA0 || c === 0x202F) bytes.push(0x20)
        else if (c >= 0x300 && c < 0x370) continue // accents split off above
        else if (c >= 0xDC00 && c < 0xE000) continue // second half of an emoji
        else bytes.push(0x3F)
    }
    return bytes.slice(0, limit)
}

function trackName(title) {
    if (!title) return toBytes('No track', 20)
    var bytes = toBytes(title, 20)
    for (var i = 0; i < bytes.length; i++) {
        if (bytes[i] !== 0x3F && bytes[i] !== 0x20) return bytes
    }
    return toBytes('(name)', 20) // for example an Arabic name
}

// ---- Bindings ----------------------------------------------------------------------
var surface = driver.mSurface
var page = driver.mMapping.makePage('Selected track')
var host = page.mHostAccess
var track = host.mTrackSelection.mMixerChannel

function listen(surfaceValue, channel, cc) {
    return surfaceValue.mMidiBinding.setInputPort(midiInput).bindToControlChange(channel, cc)
}

// A value that is not on the surface and only follows Nuendo. A button's own value
// also changes when it is pressed, so it can't be trusted for the screen.
function follow(name, hostValue, callback) {
    var variable = surface.makeCustomValueVariable(name)
    variable.mOnProcessValueChange = callback
    page.makeValueBinding(variable, hostValue)
    return variable
}

function makeKnob(p, k, setup) {
    var name = 'p' + p + 'k' + k
    // The desk has one row of knobs. Its four pages are drawn as four rows.
    var element = surface.makePushEncoder(k * 3, 3 + p * 3, 2, 2)
    var turn = element.mEncoderValue
    listen(turn, p, CC_KNOB + k).setTypeRelativeTwosComplement()
    page.makeValueBinding(turn, setup.value)
    turn.mOnProcessValueChange = function (device, value) {
        show(device, [LEVEL, p, k, clamp7(value)], 3)
    }
    turn.mOnDisplayValueChange = function (device, value) {
        show(device, [TEXT, p, k].concat(toBytes(value, 12)), 3)
    }

    var push = element.mPushValue
    listen(push, p, CC_PUSH + k)
    if (setup.push.type === 'centre') {
        var middle = surface.makeCustomValueVariable(name + 'middle')
        page.makeValueBinding(middle, setup.value)
        push.mOnProcessValueChange = function (device, value) {
            if (value > 0.5) middle.setProcessValue(device, 0.5)
        }
    } else {
        page.makeValueBinding(push, setup.push.value).setTypeToggle()
        if (setup.push.type === 'toggle') {
            follow(name + 'on', setup.push.value, function (device, value) {
                show(device, [ON, p, k, value > 0.5 ? 1 : 0], 3)
            })
        }
    }
}

var pages = makePages(track)
for (var p = 0; p < pages.length; p++) {
    for (var k = 0; k < pages[p].knobs.length; k++) makeKnob(p, k, pages[p].knobs[k])
}

function makeButton(column, cc) {
    var button = surface.makeButton(column * 2, 0, 1.5, 1.5)
    listen(button.mSurfaceValue, 0, cc)
    return button.mSurfaceValue
}

function makeLamp(index, name, hostValue) {
    follow(name, hostValue, function (device, value) {
        show(device, [LAMP, index, value > 0.5 ? 1 : 0], 2)
    })
}

var transport = host.mTransport.mValue
page.makeValueBinding(makeButton(0, CC_MUTE), track.mValue.mMute).setTypeToggle()
page.makeValueBinding(makeButton(1, CC_SOLO), track.mValue.mSolo).setTypeToggle()
page.makeCommandBinding(makeButton(2, CC_UNDO), 'Edit', 'Undo')
page.makeValueBinding(makeButton(3, CC_PLAY), transport.mStart).setTypeToggle()
page.makeValueBinding(makeButton(4, CC_STOP), transport.mStop).setTypeToggle()
page.makeValueBinding(makeButton(5, CC_REC), transport.mRecord).setTypeToggle()
page.makeValueBinding(makeButton(6, CC_LOOP), transport.mCycleActive).setTypeToggle()

makeLamp(0, 'muteLamp', track.mValue.mMute)
makeLamp(1, 'soloLamp', track.mValue.mSolo)
makeLamp(2, 'armLamp', track.mValue.mRecordEnable)
makeLamp(3, 'playLamp', transport.mStart)
makeLamp(4, 'recordLamp', transport.mRecord)
makeLamp(5, 'loopLamp', transport.mCycleActive)

// The jog dial. Pushing it switches between moving the cursor and picking a track.
function makeStep(name, cc) {
    var variable = surface.makeCustomValueVariable(name)
    listen(variable, 0, cc)
    return variable
}
page.makeCommandBinding(makeStep('cursorRight', CC_CURSOR_RIGHT), 'Transport', 'Nudge Cursor Right')
page.makeCommandBinding(makeStep('cursorLeft', CC_CURSOR_LEFT), 'Transport', 'Nudge Cursor Left')
page.makeActionBinding(makeStep('trackNext', CC_TRACK_NEXT), host.mTrackSelection.mAction.mNextTrack)
page.makeActionBinding(makeStep('trackPrev', CC_TRACK_PREV), host.mTrackSelection.mAction.mPrevTrack)

// Track name and colour. Bound twice on purpose: since Cubase 12.0.60 these two
// callbacks can stay silent for a value that is bound only once.
var title = surface.makeCustomValueVariable('trackTitle')
title.mOnTitleChange = function (device, objectTitle) {
    show(device, [NAME].concat(trackName(objectTitle)), 1)
}
title.mOnColorChange = function (device, r, g, b) {
    show(device, [COLOUR, clamp7(r), clamp7(g), clamp7(b)], 1)
}
page.makeValueBinding(title, track.mValue.mVolume)
page.makeValueBinding(title, track.mValue.mVolume)

// ---- Start, stop, and staying in touch --------------------------------------------
driver.mOnActivate = function (device) {
    for (var p = 0; p < pages.length; p++) {
        show(device, [TITLE, p].concat(toBytes(pages[p].title, 5)), 2)
        for (var k = 0; k < pages[p].knobs.length; k++) {
            show(device, [LABEL, p, k, pages[p].knobs[k].fromMiddle].concat(
                toBytes(pages[p].knobs[k].label, 4)), 3)
        }
    }
    active = true
    lastPing = 0
    sendAll(device)
}

driver.mOnDeactivate = function (device) {
    transmit(device, [END])
    active = false
}

// The desk goes back to plain MIDI if these stop, for example after a crash.
driver.mOnIdle = function (device) {
    var now = new Date().getTime()
    if (active && now - lastPing >= PING_MS) {
        lastPing = now
        transmit(device, [PING])
    }
}

// The desk asks for everything after it was plugged in again.
midiInput.mOnSysex = function (device, message) {
    if (active && message.length === 6 && message[1] === HEAD[1] && message[2] === HEAD[2] &&
        message[3] === HEAD[3] && message[4] === REFRESH) {
        lastPing = 0
        sendAll(device)
    }
}
