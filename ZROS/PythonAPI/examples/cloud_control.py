"""
Drive one of your cloud controls from Python, steered by its camera.

    python -m pip install websocket-client numpy pillow     # (or opencv-python instead of pillow)
    set ZR_API_KEY=zrk_...          (Windows)   /   export ZR_API_KEY=zrk_...   (macOS, Linux)
    python cloud_control.py         # lists your controls and uses the first one
    python cloud_control.py 2       # uses controls[2]

Make the key on the cloud site: 🕹️ Controls → 🐍 Python API → New key.

It "turns toward the light": each picture's left and right halves are
compared and the program presses the control's left / right / forward
action. A name the control doesn't have is refused by the cloud — the
program only ever sends what the control's buttons send.
"""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import zrcloud  # noqa: E402

apikey = os.environ.get("ZR_API_KEY")          # never paste the key into code you share
which = int(sys.argv[1]) if len(sys.argv) > 1 else 0


def find(actions, word):
    """The action named "<widget> <word>" (or just <word>), e.g. "D-Pad left"."""
    for name in actions:
        if name.lower() == word or name.lower().endswith(" " + word):
            return name
    return "Turn " + word        # not on this control: the cloud will refuse it


def brightness_halves(jpeg):
    """The average brightness of the picture's left and right halves (None without numpy)."""
    try:
        img = zrcloud.decode_jpeg(jpeg, "rgb")
    except ImportError:
        return None, None
    gray = img.mean(axis=2)
    w = gray.shape[1] // 2
    return float(gray[:, :w].mean()), float(gray[:, w:].mean())


def processframe(f):
    """Pick the action for this picture: turn toward the brighter side."""
    left, right = brightness_halves(f)
    if left is None:
        return MOVES["forward"]
    print("  brightness left %.0f, right %.0f" % (left, right))
    if left > right * 1.15:
        return MOVES["left"]
    if right > left * 1.15:
        return MOVES["right"]
    return MOVES["forward"]


cloudclient = zrcloud.CloudClient()
cloudclient.login(apikey)
controls = cloudclient.listcontrols()
for i, ctl in enumerate(controls):
    print(i, ctl)
c = cloudclient.attachcontrol(controls[which])
actions = c.listactions()  # print all actions scraped from the controls
print(actions.describe())
MOVES = {w: find(actions, w) for w in ("forward", "left", "right")}
try:
    for i in range(0, 3):
        if c.hasvideo():
            f = c.grabframe()
            # do processing of frame here
            action = processframe(f)
            # send the appropriate action
            if action in actions:
                c.sendaction(action)
                print("sent", action)
                time.sleep(0.3)        # let the tap (0.25 s) happen before the next one
            else:
                print("action not allowed", action)
    print("telemetry:", c.telemetry())
finally:
    c.detach()
