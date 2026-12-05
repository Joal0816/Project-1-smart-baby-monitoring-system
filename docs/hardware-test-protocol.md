# Hardware evidence protocol

Use this after the firmware is flashed and the backend is running. Record the
date, board revision, firmware commit, and exact commands with every result.
Do not attach electronics or cables to an infant.

## 1. Controlled sensor changes

Open the ST-Link VCP at 115200 8N1 and the caregiver dashboard. Capture the
timestamped reading before and after each change.

| Sensor | Controlled action | Expected evidence |
|---|---|---|
| AHT21 temperature/humidity | Warm breath near the sensor for 10–15 s, then let it recover | Temperature and humidity rise, then fall; record both values and timestamps |
| AP3216C light | Cover the sensor, then uncover it under room light | `light_lux` changes clearly; record both values |
| AP3216C proximity | Place a flat object 2–5 cm from the sensor, then remove it | `proximity_state` changes `clear` ↔ `obstructed`; record both |
| ICM20608 tilt | Tilt the board approximately ±30° around each axis, then return to rest | `tilt_deg` changes by at least 10°; record payloads |
| ICM20608 motion | Tap or move the fixture gently, then leave it still | Motion/tilt reading changes without claiming infant movement |

A reference thermometer/lux meter is preferred where available; otherwise state
that the comparison is relative.

## 2. External microphone decision

The PDF asks for an external microphone or audio-capture module. The current
verified path is the onboard ES8388 electret on LINPUT1; CN3 is untested.

- Test a known TRS/TRRS microphone on CN3 and record whether `audio: window
  ready` and a valid classifier result occur.
- If CN3 is not compatible, record the instructor's approval for the onboard
  electret path and state that external-mic compliance is not claimed.

## 3. Live board + phone video

Use `docs/demo-script.md` as the shot list. The final recording must show:

1. The real RT-Spark board and a physical phone in the same continuous frame.
2. Live temperature, humidity, light, proximity, and tilt/device-motion values.
3. A cry fixture triggering `Possible baby cry`, the notification, and History.
4. Acknowledgement (`Mark reviewed`) and the updated History row.
5. Wi-Fi loss and recovery, with stale/offline state and queue drain.
6. The safety statement: educational prototype, not a medical device.

Replace `docs/little-monitor-physical-demo.mp4`; the current file is a
photo-based cut, not live board motion.

## 4. Evidence table

| Test | Observed result | Evidence file / timestamp |
|---|---|---|
| AHT21 warm breath | Pending | |
| AP3216C cover/uncover | Pending | |
| AP3216C near object | Pending | |
| ICM20608 tilt ±30° | Pending | |
| External mic on CN3 or approval | Pending | |
| Live board + phone video | Pending | |

Update this table only after the test is performed.
