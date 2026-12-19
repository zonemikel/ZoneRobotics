"""
zrcloud — drive your ZoneRobotics cloud controls from Python
=============================================================

Use the controls on your cloud account — the ones you made in the Control
Creator and the ones other people shared with you — from your own program:
list them, attach to one, read its camera and press its buttons.

A program can only do what the control's buttons do. Each button, slider,
joystick… on the control is an *action* with a name; you send actions by
name and the cloud turns each one into exactly the commands that widget
sends. Anything else is refused before it gets near the bot. Turns, time
limits and cooldowns work the same as on the web page, and your turns show
up in the bot owner's Activity like anyone else's.

Install
-------
    python -m pip install websocket-client

    One file, Python 3.8+. websocket-client 1.6.4 and newer both work here
    (this talks to the cloud server, not to the bot's own WebSocket).
    For grabframe(decode=...): numpy plus OpenCV (cv2) or Pillow.

Get an API key
--------------
On the cloud site: 🕹️ Controls → 🐍 Python API → New key. It is shown once.
Keep it out of code you share — put it in the ZR_API_KEY environment
variable and call login() without an argument.

Quick start
-----------
    import zrcloud

    cloud = zrcloud.CloudClient()
    cloud.login()                       # the key from ZR_API_KEY
    controls = cloud.listcontrols()
    print(controls)

    with cloud.attachcontrol(controls[0]) as c:
        actions = c.listactions()       # the names of its buttons, sliders…
        print(actions.describe())
        c.sendaction(actions[0])        # press one
        if c.hasvideo():
            jpeg = c.grabframe()        # the newest picture (JPEG bytes)

Actions
-------
    c.sendaction("Claw drop")                 # a button: one press
    c.sendaction("D-Pad forward", hold=1.5)   # held 1.5 s, then let go (default: a 0.25 s tap)
    c.sendaction("D-Pad forward", False)      # let go now
    c.sendaction("Speed", 120)                # a slider: a number in its range
    c.sendaction("Car drive", (0.6, -0.2))    # (throttle, steer), each -1..1 — kept until changed
    c.sendaction("Car stop")
    c.sendaction("Camera", {"pan": 90})       # a pan / tilt
    c.sendaction("Lights", True)              # a toggle (no value = flip)
    c.sendaction("LEDs color", "#ff8800")

listactions().details[name] says what each action takes.

A Car / Tank drive or a joystick sent without hold= is kept until changed
while your program keeps sending actions: after 8 s without one, it is let
go and the motors stop (the pings this module sends and picture requests
don't count, so a drive loop stopped at a breakpoint stops the bot; a hold=
you asked for still runs to its end). A program that does nothing for 5
minutes is detached so others get the bot.
"""
from __future__ import annotations

import io
import json
import logging
import os
import platform
import ssl
import struct
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Callable, Dict, List, Optional, Union

try:
    import websocket  # pip install websocket-client
except ImportError as _e:  # pragma: no cover
    raise ImportError(
        "zrcloud needs the 'websocket-client' package.\n"
        "  Install it with:  python -m pip install websocket-client"
    ) from _e

__version__ = "1.0.0"
__all__ = [
    "CloudClient", "Control", "ControlSession", "Action", "ActionList",
    "ZRError", "AuthError", "NotFound", "Busy", "Cooldown", "BotOffline", "LinkFailed",
    "NotAllowed", "BadValue", "RateLimited", "NoVideo", "FrameTimeout", "SessionEnded", "decode_jpeg",
]

DEFAULT_SERVER = "https://bot.zonerobotics.com:9000"
PING_EVERY = 2.0          # s — keeps the link up (pings don't keep a drive going)
QUIET_LIMIT = 30.0        # s with nothing from the cloud → the link is gone

log = logging.getLogger("zrcloud")


# ─── Errors ──────────────────────────────────────────────────────────────────
class ZRError(Exception):
    """Something the cloud refused or couldn't do. .code is the cloud's code."""

    def __init__(self, message: str, code: Optional[str] = None, **info: Any):
        super().__init__(message)
        self.message = message
        self.code = code
        self.info = info


class AuthError(ZRError):
    """The API key doesn't work (revoked, mistyped, account off), or too many wrong keys came from your address."""


class NotFound(ZRError):
    """No such control for this key (not shared with you, or deleted)."""


class Busy(ZRError):
    """Someone else is using the bot. .seconds_left: when their timed turn ends (None if not timed)."""

    @property
    def seconds_left(self) -> Optional[float]:
        ms = self.info.get("freeInMs")
        return None if ms is None else ms / 1000.0


class Cooldown(ZRError):
    """Your timed turn just ended; others get a go first. .seconds_left: until you can attach again."""

    @property
    def seconds_left(self) -> Optional[float]:
        ms = self.info.get("cooldownMs")
        return None if ms is None else ms / 1000.0


class BotOffline(ZRError):
    """The control's bot is offline (or restarting)."""


class LinkFailed(ZRError):
    """The cloud reached the bot but the link didn't come up. Trying again usually works."""


class NotAllowed(ZRError):
    """Not an action of this control."""


class BadValue(ZRError, ValueError):
    """The value doesn't fit the action (out of range, wrong kind…)."""


class RateLimited(ZRError):
    """Too much at once — slow down."""


class NoVideo(ZRError):
    """This control has no video."""


class FrameTimeout(ZRError, TimeoutError):
    """No new picture arrived in time."""


class SessionEnded(ZRError):
    """The session is over. .reason says why (detached, turn_over, idle, bot_offline, …)."""

    @property
    def reason(self) -> Optional[str]:
        return self.code


_ERRORS = {
    "auth": AuthError, "auth_paused": AuthError, "not_found": NotFound, "busy": Busy,
    "cooldown": Cooldown, "offline": BotOffline, "link_failed": LinkFailed,
    "not_allowed": NotAllowed, "bad_value": BadValue, "rate_limited": RateLimited,
    "no_video": NoVideo, "timeout": FrameTimeout, "ended": SessionEnded, "ending": SessionEnded,
}


def _error(code: Optional[str], message: str, **info: Any) -> ZRError:
    return _ERRORS.get(code or "", ZRError)(message or (code or "error"), code, **info)


def _encode(obj: Dict[str, Any]) -> str:
    # (a value that can't be sent is the caller's mistake: BadValue, and the
    # session stays as it is)
    try:
        return json.dumps(obj, default=_jsonable, allow_nan=False)
    except ValueError as e:
        why = "NaN and infinity aren't numbers the bot can take" if "float" in str(e) else str(e)
        raise BadValue("This value can't be sent: %s." % why, "bad_value") from None
    except TypeError as e:
        raise BadValue(str(e), "bad_value") from None


def _is_local(url: str) -> bool:
    try:
        host = (urllib.parse.urlsplit(url).hostname or "").lower()
    except ValueError:
        return False
    return host in ("localhost", "127.0.0.1", "::1")


def _jsonable(o: Any) -> Any:
    # numpy numbers and arrays (frame processing) → plain Python
    if hasattr(o, "tolist"):
        return o.tolist()
    if hasattr(o, "item"):
        return o.item()
    if isinstance(o, (set, frozenset)):
        return list(o)
    raise TypeError("%r can't be sent as a value" % (o,))


def _user_agent() -> str:
    return "zrcloud/%s python/%s" % (__version__, platform.python_version())


# ─── What the cloud lists ────────────────────────────────────────────────────
class Control:
    """A control you may use (from CloudClient.listcontrols())."""

    def __init__(self, d: Dict[str, Any]):
        self.raw = d
        self.id: int = d.get("id")
        self.name: str = d.get("name") or ""
        self.bot: Optional[str] = d.get("bot")
        self.bot_id: Optional[str] = d.get("botId")
        self.online: bool = bool(d.get("online"))
        self.status: str = d.get("status") or "offline"          # free | busy | you | offline
        ms = d.get("freeInMs")
        self.free_in: Optional[float] = None if ms is None else ms / 1000.0
        self.owner: str = d.get("owner") or ""                   # "me", or the owner's name
        self.access: str = d.get("access") or ""                 # owner | shared | public
        self.shared: bool = bool(d.get("shared"))
        self.has_video: bool = bool(d.get("hasVideo"))
        self.time_limit: int = int(d.get("timeLimitSec") or 0)   # seconds per turn, 0 = no limit
        self.usable: bool = bool(d.get("usable", True))
        self.why: Optional[str] = d.get("why")

    def __repr__(self) -> str:
        bits = [self.status if self.usable else "no bot"]
        bits.append("yours" if self.access == "owner" else ("public, by " if self.access == "public" else "shared by ") + self.owner)
        if self.has_video:
            bits.append("video")
        if self.time_limit:
            bits.append("%d s turns" % self.time_limit)
        return "<Control #%s %r on %s — %s>" % (self.id, self.name, self.bot or "no bot", ", ".join(bits))


class Action:
    """One action of an attached control: .name, .widget, .part, .value (what it
    takes), .hold (can be held with hold=seconds), .help."""

    def __init__(self, d: Dict[str, Any]):
        self.raw = d
        self.name: str = d.get("name") or ""
        self.widget: str = d.get("widget") or ""
        self.part: Optional[str] = d.get("part")
        self.value: Optional[Dict[str, Any]] = d.get("value")
        self.hold: bool = bool(d.get("hold"))
        self.help: str = d.get("help") or ""

    def takes(self) -> str:
        v = self.value or {}
        t = v.get("type")
        if t in (None, "none"):
            return "no value"
        if t == "press":
            return "no value (False lets go)"
        if t == "bool":
            return "True / False (none = flip)"
        if t == "number":
            names = (" or " + " / ".join('"%s"' % n for n in v["names"])) if v.get("names") else ""
            return "a number %s…%s%s" % (v.get("min"), v.get("max"), names)
        if t == "xy":
            return "(%s) each -1…1, or \"center\"" % ", ".join(v.get("names") or ["x", "y"])
        if t == "angles":
            return "(pan, tilt) or {\"pan\": a} / {\"tilt\": a}"
        if t == "color":
            return "\"#rrggbb\" or (r, g, b)"
        if t == "choice":
            return "one of: " + ", ".join(v.get("choices") or []) + (" (or a drawing's name)" if v.get("more") else "")
        if t == "text":
            return "text, at most %s letters" % v.get("maxLength")
        return t

    def __repr__(self) -> str:
        return "<Action %r: %s%s>" % (self.name, self.takes(), ", hold=seconds" if self.hold else "")


class ActionList(list):
    """The names of a control's actions (a list of str). `name in actions` also
    matches regardless of upper / lower case, like sendaction(). .details[name]
    → Action; .unavailable → the control's widgets a program can't use, and why."""

    def __init__(self, actions: List[Action], unavailable: Optional[List[Dict[str, Any]]] = None):
        super().__init__(a.name for a in actions)
        self.details: Dict[str, Action] = {a.name: a for a in actions}
        self.unavailable: List[Dict[str, Any]] = list(unavailable or [])
        self._lower = {a.name.lower(): a.name for a in actions}

    def __contains__(self, name: object) -> bool:
        if isinstance(name, str):
            return list.__contains__(self, name) or name.strip().lower() in self._lower
        return False

    def get(self, name: str) -> Optional[Action]:
        """The Action for a name (any case), or None."""
        if not isinstance(name, str):
            return None
        return self.details.get(name) or self.details.get(self._lower.get(name.strip().lower(), ""))

    def describe(self) -> str:
        """A readable list: each action, what it takes, what it does."""
        lines = ["%-28s %s%s — %s" % (a.name, a.takes(), ", hold=seconds" if a.hold else "", a.help) for a in self.details.values()]
        for u in self.unavailable:
            lines.append("%-28s (not available: %s)" % (u.get("name"), u.get("reason")))
        return "\n".join(lines)


# ─── The client ──────────────────────────────────────────────────────────────
class CloudClient:
    """Your cloud account, through an API key.

    server:    the cloud server (default https://bot.zonerobotics.com:9000, or
               the ZR_CLOUD_SERVER environment variable)
    verify:    check the server's certificate (keep True)
    ca_bundle: a CA file to check it with, if not the system's (or the
               ZR_CLOUD_CA_BUNDLE environment variable; for a test server)
    timeout:   seconds for each request
    """

    def __init__(self, server: Optional[str] = None, verify: bool = True,
                 ca_bundle: Optional[str] = None, timeout: float = 15.0):
        self.server = (server or os.environ.get("ZR_CLOUD_SERVER") or DEFAULT_SERVER).rstrip("/")
        if not self.server.startswith(("https://", "http://")):
            self.server = "https://" + self.server
        if self.server.startswith("http://") and not _is_local(self.server):
            # (the API key would cross the network readable by anyone on the way)
            raise ValueError("Use an https:// server — http:// only works for localhost.")
        self.verify = verify
        self.ca_bundle = ca_bundle or os.environ.get("ZR_CLOUD_CA_BUNDLE") or None
        self.timeout = timeout
        self.me: Optional[Dict[str, Any]] = None
        self._key: Optional[str] = None
        self._sessions: List[ControlSession] = []

    def __repr__(self) -> str:
        who = (self.me or {}).get("user", {}).get("name")
        return "<CloudClient %s%s>" % (self.server, (" as " + who) if who else " (not logged in)")

    # — http —
    def _ssl_context(self) -> Optional[ssl.SSLContext]:
        if not self.server.startswith("https://"):
            return None
        if not self.verify:
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            return ctx
        return ssl.create_default_context(cafile=self.ca_bundle) if self.ca_bundle else ssl.create_default_context()

    def _get(self, path: str, key: Optional[str] = None) -> Dict[str, Any]:
        k = key or self._key
        if not k:
            raise AuthError("Call login(apikey) first.", "auth")
        req = urllib.request.Request(self.server + path, headers={
            "Authorization": "Bearer " + k, "Accept": "application/json", "User-Agent": _user_agent()})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout, context=self._ssl_context()) as r:
                body = json.loads(r.read().decode("utf-8") or "{}")
        except urllib.error.HTTPError as e:
            try:
                body = json.loads(e.read().decode("utf-8") or "{}")
            except Exception:
                body = {}
            raise _error(body.get("error"), body.get("message") or ("HTTP %s from the cloud" % e.code),
                         **{k2: v for k2, v in body.items() if k2 not in ("ok", "error", "message")}) from None
        except urllib.error.URLError as e:
            raise ZRError("Can't reach the cloud at %s (%s)" % (self.server, e.reason), "unreachable") from None
        if not isinstance(body, dict) or body.get("ok") is False:
            raise _error(body.get("error") if isinstance(body, dict) else None, "The cloud refused: %r" % (body,))
        return body

    # — the API —
    def login(self, apikey: Optional[str] = None) -> Dict[str, Any]:
        """Use this API key (or the ZR_API_KEY environment variable). Checks it
        with the cloud and returns who it belongs to."""
        key = (apikey or os.environ.get("ZR_API_KEY") or "").strip()
        if not key:
            raise AuthError("No API key: pass one to login(), or set ZR_API_KEY. Make one on 🕹️ Controls → 🐍 Python API.", "auth")
        if not key.startswith("zrk_"):
            raise AuthError("That doesn't look like a ZoneRobotics API key (they start with zrk_).", "auth")
        self.me = self._get("/api/v1/me", key)
        self._key = key
        return self.me

    def listcontrols(self) -> List[Control]:
        """The controls you may use: yours first, then shared and public ones."""
        return [Control(d) for d in self._get("/api/v1/controls").get("controls", [])]

    def _control_id(self, control: Union[Control, int, str]) -> int:
        if isinstance(control, Control):
            return int(control.id)
        if isinstance(control, bool):
            raise TypeError("attachcontrol() takes a Control, its id or its name")
        if isinstance(control, int):
            return control
        if isinstance(control, str):
            s = control.strip()
            if s.isdigit():
                return int(s)
            hits = [c for c in self.listcontrols() if c.name.lower() == s.lower()]
            if not hits:
                raise NotFound("No control called %r (see listcontrols())." % s, "not_found")
            if len(hits) > 1:
                raise ZRError("%d controls are called %r — pass the one you want from listcontrols()." % (len(hits), s), "ambiguous")
            return int(hits[0].id)
        raise TypeError("attachcontrol() takes a Control, its id or its name")

    def attachcontrol(self, control: Union[Control, int, str], timeout: float = 60.0) -> "ControlSession":
        """Attach to a control: the cloud connects to its bot for you.
        Returns a ControlSession (also a context manager: detaches at the end).
        Raises Busy, Cooldown, BotOffline, LinkFailed, NotFound, AuthError…"""
        if not self._key:
            raise AuthError("Call login(apikey) first.", "auth")
        cid = self._control_id(control)
        url = ("wss://" + self.server[len("https://"):]) if self.server.startswith("https://") else ("ws://" + self.server[len("http://"):])
        sslopt: Dict[str, Any] = {}
        if url.startswith("wss://"):
            if not self.verify:
                sslopt = {"cert_reqs": ssl.CERT_NONE, "check_hostname": False}
            elif self.ca_bundle:
                sslopt = {"cert_reqs": ssl.CERT_REQUIRED, "ca_certs": self.ca_bundle}
            else:
                sslopt = {"cert_reqs": ssl.CERT_REQUIRED}
        try:
            ws = websocket.create_connection(url + "/api/v1/session", timeout=self.timeout, sslopt=sslopt,
                                             header=["User-Agent: " + _user_agent()], enable_multithread=True)
        except Exception as e:
            raise ZRError("Can't reach the cloud at %s (%s)" % (self.server, e), "unreachable") from None
        try:
            ws.send(json.dumps({"type": "hello", "key": self._key, "control": cid, "sdk": _user_agent()}))
            deadline = time.monotonic() + timeout
            timer = None
            while True:
                left = deadline - time.monotonic()
                if left <= 0:
                    raise LinkFailed("The bot didn't come up within %d s — try again." % timeout, "link_failed")
                ws.settimeout(min(left, self.timeout))
                try:
                    op, data = ws.recv_data()
                except websocket.WebSocketTimeoutException:
                    continue
                if op == websocket.ABNF.OPCODE_CLOSE:
                    raise ZRError("The cloud closed the connection.", "closed")
                if op != websocket.ABNF.OPCODE_TEXT:
                    continue
                m = json.loads(data.decode("utf-8"))
                t = m.get("type")
                if t == "status":
                    log.debug("attach: %s", m.get("state"))
                elif t == "timer":
                    timer = m
                elif t == "attached":
                    s = ControlSession(self, ws, m, timer)
                    self._sessions.append(s)
                    return s
                elif t in ("error", "ended"):
                    raise _error(m.get("code") or m.get("reason"), m.get("message") or "The cloud refused.",
                                 **{k: v for k, v in m.items() if k not in ("type", "code", "reason", "message")})
        except BaseException:
            try:
                ws.close()
            except Exception:
                pass
            raise

    def close(self) -> None:
        """Detach every session this client attached."""
        for s in list(self._sessions):
            s.detach()

    def __enter__(self) -> "CloudClient":
        return self

    def __exit__(self, *exc: Any) -> None:
        self.close()


class ControlSession:
    """An attached control (from CloudClient.attachcontrol()).

    .control  the control's {id, name, bot, owner, access}
    .mode     'A' (yours / you manage the bot) or 'P' (shared with you)
    .time_limit  seconds per turn (0 = no limit)
    .bot_errors  the bot's latest error answers (wrong pin, no camera…)
    """

    def __init__(self, client: CloudClient, ws: Any, attached: Dict[str, Any], timer: Optional[Dict[str, Any]] = None):
        self._client = client
        self._ws = ws
        self._lock = threading.Lock()
        self._cond = threading.Condition()
        self._results: Dict[int, Any] = {}
        self._next_id = 1
        self._frame_seq = 0
        self._telemetry: Optional[Dict[str, Any]] = None
        self._telemetry_at: Optional[float] = None
        self._ends_at: Optional[float] = None
        self._heard_at = time.monotonic()
        self.ended = False
        self.end_reason: Optional[str] = None
        self.end_message: Optional[str] = None
        self.end_info: Dict[str, Any] = {}
        self.bot_errors: List[Dict[str, Any]] = []
        self.last_frame: Optional[Dict[str, Any]] = None
        self.session_id = attached.get("session")
        self.control: Dict[str, Any] = attached.get("control") or {}
        self.mode: str = attached.get("mode") or ""
        self.time_limit: int = int(attached.get("timeLimitSec") or 0)
        self.limits: Dict[str, Any] = attached.get("limits") or {}
        self._has_video = bool(attached.get("hasVideo"))
        self._actions = ActionList([Action(a) for a in attached.get("actions") or []], attached.get("unavailable"))
        left = attached.get("timeLeftMs")
        if left is None and timer:
            left = timer.get("timeLeftMs")
        if left is not None:
            self._ends_at = time.monotonic() + left / 1000.0
        self._ws.settimeout(5.0)
        self._reader = threading.Thread(target=self._read_loop, name="zrcloud-reader", daemon=True)
        self._pinger = threading.Thread(target=self._ping_loop, name="zrcloud-ping", daemon=True)
        self._reader.start()
        self._pinger.start()

    def __repr__(self) -> str:
        state = ("ended: " + str(self.end_reason)) if self.ended else "attached"
        return "<ControlSession %r on %s — %s, %d actions>" % (self.control.get("name"), self.control.get("bot"), state, len(self._actions))

    # — what it has —
    def listactions(self) -> ActionList:
        """The names of the control's actions (its buttons, sliders, joysticks…).
        .details[name] says what each takes; .describe() prints them all."""
        return self._actions

    def hasvideo(self) -> bool:
        """True if the control shows the bot's video."""
        return self._has_video

    def telemetry(self) -> Optional[Dict[str, Any]]:
        """The bot's latest telemetry (battery, Wi-Fi, …) as a dict, or None yet."""
        with self._cond:
            return dict(self._telemetry) if self._telemetry is not None else None

    def time_left(self) -> Optional[float]:
        """Seconds left in a timed turn (None: no limit, or not started yet)."""
        if self._ends_at is None:
            return None
        return max(0.0, self._ends_at - time.monotonic())

    # — doing things —
    def sendaction(self, name: str, value: Any = None, hold: Optional[float] = None, timeout: float = 10.0) -> bool:
        """Send one of the control's actions (a name from listactions()).
        value: what the action takes (see .details); hold: seconds to keep a
        button / arrow held (default a short tap). Returns True when its
        commands are on their way to the bot, False when there was nothing new
        to send (a button already held is just held longer). Commands go out
        paced like the web page sends them, and a newer one for the same motor
        or pin replaces one still waiting — give a tap time to happen before
        the next. Raises NotAllowed for a name that isn't an action, BadValue,
        RateLimited, SessionEnded."""
        if not isinstance(name, str) or not name:
            raise NotAllowed("sendaction() takes an action's name (see listactions()).", "not_allowed")
        msg: Dict[str, Any] = {"type": "action", "name": name}
        if value is not None:
            msg["value"] = value
        if hold is not None:
            msg["hold"] = hold
        r = self._request(msg, timeout)
        if r.get("ok"):
            return bool(r.get("sent", True))
        raise _error(r.get("code"), r.get("error") or "refused")

    def grabframe(self, timeout: float = 5.0, decode: Union[bool, str] = False, newer: bool = True) -> Any:
        """The newest picture from the bot's camera.

        newer=True waits for a picture newer than the last one you got (so a
        loop runs at the camera's pace). decode=False → JPEG bytes;
        True or "bgr" → a numpy array in OpenCV's BGR order; "rgb" → RGB;
        "pil" → a PIL.Image. .last_frame has its {seq, ts, at, bytes}.
        Raises NoVideo, FrameTimeout, SessionEnded."""
        msg = {"type": "frame", "after": self._frame_seq if newer else 0, "timeout": float(timeout)}
        r = self._request(msg, timeout + 10.0)
        if isinstance(r, dict):
            raise _error(r.get("code"), r.get("error") or "no picture")
        info, jpeg = r
        self._frame_seq = max(self._frame_seq, int(info.get("seq") or 0))
        self.last_frame = info
        return decode_jpeg(jpeg, decode) if decode else jpeg

    def detach(self) -> None:
        """Let go of everything and leave the control (frees the bot)."""
        if self.ended:
            return
        try:
            self._send({"type": "detach"})
        except Exception:
            pass
        with self._cond:
            self._cond.wait_for(lambda: self.ended, timeout=3.0)
        self._finish("detached", "Detached.")

    def __enter__(self) -> "ControlSession":
        return self

    def __exit__(self, *exc: Any) -> None:
        self.detach()

    # — the link —
    def _send(self, obj: Dict[str, Any]) -> None:
        self._send_text(_encode(obj))

    def _send_text(self, text: str) -> None:
        with self._lock:
            self._ws.send(text)

    def _request(self, msg: Dict[str, Any], timeout: float) -> Any:
        self._raise_if_ended()
        with self._cond:
            rid = self._next_id
            self._next_id += 1
        msg["id"] = rid
        text = _encode(msg)          # (BadValue here: nothing was sent)
        with self._cond:
            self._results[rid] = None
        try:
            self._send_text(text)
        except Exception:
            with self._cond:
                self._results.pop(rid, None)
            self._finish("connection_lost", "The connection to the cloud dropped.")
            self._raise_if_ended()
            raise
        with self._cond:
            got = self._cond.wait_for(lambda: self._results.get(rid) is not None or self.ended, timeout=timeout)
            r = self._results.pop(rid, None)
        if r is not None:
            return r
        self._raise_if_ended()
        if not got:
            raise ZRError("The cloud didn't answer within %.0f s." % timeout, "no_answer")
        raise ZRError("No answer.", "no_answer")

    def _raise_if_ended(self) -> None:
        if self.ended:
            raise SessionEnded(self.end_message or "The session has ended.", self.end_reason, **self.end_info)

    def _finish(self, reason: str, message: str, info: Optional[Dict[str, Any]] = None) -> None:
        with self._cond:
            if not self.ended:
                self.ended = True
                self.end_reason = reason
                self.end_message = message
                self.end_info = info or {}
            self._cond.notify_all()
        try:
            self._ws.close(timeout=1)
        except Exception:
            pass
        try:
            self._client._sessions.remove(self)
        except ValueError:
            pass
        if reason not in ("detached",):
            log.warning("zrcloud: the session ended (%s): %s", reason, message)

    def _ping_loop(self) -> None:
        while not self.ended:
            time.sleep(PING_EVERY)
            if self.ended:
                return
            try:
                self._send({"type": "ping"})
            except Exception:
                self._finish("connection_lost", "The connection to the cloud dropped.")
                return

    def _read_loop(self) -> None:
        while not self.ended:
            try:
                op, data = self._ws.recv_data()
            except websocket.WebSocketTimeoutException:
                if time.monotonic() - self._heard_at > QUIET_LIMIT:
                    self._finish("connection_lost", "Nothing from the cloud for %d s." % QUIET_LIMIT)
                    return
                continue
            except Exception:
                if not self.ended:
                    self._finish("connection_lost", "The connection to the cloud dropped.")
                return
            self._heard_at = time.monotonic()
            if op == websocket.ABNF.OPCODE_CLOSE:
                self._finish(self.end_reason or "closed", self.end_message or "The cloud closed the connection.")
                return
            if op == websocket.ABNF.OPCODE_BINARY:
                self._on_frame(data)
            elif op == websocket.ABNF.OPCODE_TEXT:
                try:
                    m = json.loads(data.decode("utf-8"))
                except ValueError:
                    continue
                if isinstance(m, dict):
                    self._on_message(m)

    def _on_frame(self, data: bytes) -> None:
        if len(data) < 8 or data[:4] != b"ZRF1":
            return
        n = struct.unpack(">I", data[4:8])[0]
        try:
            info = json.loads(data[8:8 + n].decode("utf-8"))
        except ValueError:
            return
        jpeg = bytes(data[8 + n:])
        with self._cond:
            if info.get("id") in self._results:
                self._results[info["id"]] = (info, jpeg)
                self._cond.notify_all()

    def _on_message(self, m: Dict[str, Any]) -> None:
        t = m.get("type")
        if t == "result":
            with self._cond:
                if m.get("id") in self._results:
                    self._results[m["id"]] = m
                    self._cond.notify_all()
            if m.get("id") is None and not m.get("ok"):
                log.warning("zrcloud: the cloud refused a message: %s", m.get("error"))
        elif t == "telemetry":
            with self._cond:
                if isinstance(m.get("data"), dict):
                    self._telemetry = m["data"]
                    self._telemetry_at = time.time()
        elif t == "timer":
            if m.get("timeLeftMs") is not None:
                self._ends_at = time.monotonic() + m["timeLeftMs"] / 1000.0
        elif t == "notice":
            log.warning("zrcloud: %s", m.get("message"))
        elif t == "bot_error":
            self.bot_errors.append({"error": m.get("error"), "device": m.get("device"), "action": m.get("action"), "at": time.time()})
            del self.bot_errors[:-50]
            log.info("zrcloud: the bot said: %s", m.get("error"))
        elif t in ("ended", "error"):
            info = {k: v for k, v in m.items() if k not in ("type", "reason", "code", "message")}
            self._finish(m.get("reason") or m.get("code") or "ended", m.get("message") or "The session ended.", info)


def decode_jpeg(jpeg: bytes, how: Union[bool, str] = "bgr") -> Any:
    """JPEG bytes → a numpy array ("bgr", OpenCV's order, or "rgb") or a PIL.Image ("pil")."""
    how = "bgr" if how is True else str(how).lower()
    if how not in ("bgr", "rgb", "pil"):
        raise ValueError('decode is False, True, "bgr", "rgb" or "pil"')
    if how == "pil":
        from PIL import Image  # pip install pillow
        return Image.open(io.BytesIO(jpeg))
    import numpy as np  # pip install numpy
    try:
        import cv2  # pip install opencv-python
        img = cv2.imdecode(np.frombuffer(jpeg, dtype=np.uint8), cv2.IMREAD_COLOR)
        if img is None:
            raise ValueError("not a picture")
        return img if how == "bgr" else cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    except ImportError:
        try:
            from PIL import Image
        except ImportError:
            raise ImportError("grabframe(decode=...) needs OpenCV (pip install opencv-python) or Pillow (pip install pillow)") from None
        rgb = np.asarray(Image.open(io.BytesIO(jpeg)).convert("RGB"))
        return rgb if how == "rgb" else rgb[:, :, ::-1].copy()
