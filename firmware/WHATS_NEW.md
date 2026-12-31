# ZoneRobotics firmware — what's new

Changes in each firmware release, newest first. Your bot's own page shows the
ones that are newer than the firmware it runs. To update a bot: open its page
on your Wi-Fi → **🔄 Update** → **Update from Server**.

<!-- The bot page reads this file. Keep the format: one heading per release,
     "## <version> — <YYYY-MM-DD>", where <version> is the release file's
     version without the date (ZoneRobotics_v1.0.7.868c49c-20261125.bin →
     1.0.7.868c49c) and the date is the one in the file name; then "- " bullet
     points in plain language. Newest first. -->

## 1.0.7.edb2af9 — 2026-12-31
- 🗺️ Map (#69): close to a plain wall with no tag in view, the map could think the bot had stopped. It then fell up to 9 cm behind until the next tag. It now keeps counting there.

## 1.0.7.add41d4 — 2026-12-31
- 🗺️ Map (#69): the bot no longer jumps from one place to another when it turns from tag to tag. That came from tags that are bigger on paper than the map says. The map now works out their real size by itself, and ⚙ Map & bot offers it on a "Use" button. Measuring the black square is still best.
- 🗺️ Map: a press anywhere outside ⚙ Map & bot closes it, and what you were typing still counts. The numbers on the map keep their places, so the text no longer moves about.
- 🗺️ Map: it notices sooner that the bot stands still, for example when it has run up against something. So 🏠 To the dock gets there more often.
- MPU6050: the |a| number on /tank and /car was 100 times too big. It now shows about 1 g while the bot stands still.
- 🛞 Servo tracks (#65): Now beside Full battery / Low battery also takes the stop points in use, so it no longer matters whether you press it before or after you set them. A number field left empty goes back to the bot's value; it used to count as 0.
- 🛞 Servo tracks: ○ Servos off right after a stop, and a restart in the middle of a drive, now always send the stop signal first. Some servos keep turning without it.
- Control Creator: new 🗺️ Minimap. Import a map file and everybody who uses the control sees where the bot is, with nothing on it to press. The file comes from the bot's Map (⚙ Map & bot → 💾 Save) or from the Playground (⬇ Export).
- Control Creator: new 🧭 Gyro Ball: heading, pitch and roll in one, for bots with an MPU6050. And the line of numbers above the video stays put: SIGNAL going from 4 ms to 17 ms no longer shifts the rest.

## 1.0.7.14dc7dc — 2026-12-31
- 🛞 Servo tracks (#65): a parked bot no longer creeps. The track servos get no signal from the start until someone drives, and none again 2 seconds after a stop. Any move turns them back on by itself: the pages, the cloud, programs and the Nunchuk. Set the time in /tank → ⚙ Settings → Tracks.
- New ● Servos on / ○ Servos off button beside the drive controls on /tank: off stops the tracks and cuts their signal at once, on holds them at their stop points for a minute. Driving turns them on too.
- 🔋 The stop point can follow the battery: tick "Stop point follows the battery" and set the stop points for a full and for a low battery. The bot works out the ones in between from its voltage, and the page shows what it uses now.
- For programs and the Python API: tank setTracks takes letGo, byBattery, stopLeftLow, stopRightLow, fullMv and lowMv, and the new tank action signal {"on": true or false} turns the track servos' signal on or off.

## 1.0.7.e82915d — 2026-12-19
- 🗺️ New: a Map on /tank and /car (the ToF panel, 🗺️ Map). Your arena from above on a cm grid: walls, obstacles, the dock and the AprilTags, and a dot for the bot with its X, Y, heading, speed and the path it took. Set it up in ⚙ Map & bot or load a map file (JSON).
- 🏷 AprilTags in the video tell the bot exactly where it is: put one on each wall and leave the white edge on. In between it goes by the MPU6050 (if there is one), by what moves in the picture and by how long its tracks ran. It learns the bot's real speed by itself.
- 🏠 To the dock and 🚩 Drive to… on /tank: the bot drives there by itself, round everything on the map. ■ STOP, any drive button or key takes over at once, and it stops when the video or the connection is gone.
- ⚠ The map says when the bot is stuck: its motors run, but nothing moves in the picture.
- /tank: a held drive button now drives without pauses. Until now the bot stopped after 100 ms and waited for the next command, so it only drove two thirds of the time. It's quicker now: lower Power if it's too much.
- For programs and the Python API: a tank's forward, backward, left and right take an optional "ms" (1 to 5000), that move's own stop time, the same as raw.
- MPU6050: the heading follows a turn more exactly and no longer stands still in a smooth, wide curve. The chip now smooths at 10 Hz, so a short knock reads a bit lower on $accel_x, $accel_y and $accel_z.

## 1.0.7.b6d8eee — 2026-12-18
- 🔋 While it charges, the bot now shows an estimate of its battery, like a laptop: ⚡ ~65% and about how long to full (in the cloud too). It can't measure the battery on the charger, so it counts on from the last level it measured. Set the battery size and charge current in Info → 🔋 Battery.
- 💡 On the charger the LEDs show the battery for a few seconds, then just one dim light: red, amber or green by how full it is, breathing while it charges and steady green when full — so the LEDs take almost nothing from the charger.
- 🪫 The LEDs now warn when the battery is low (20% by default, set it in Info → 🔋 Battery): a red empty battery blinks for 3 seconds, then one red light blinks every 3 seconds while nothing else is showing. The new 🪫 box on the 💡 LEDs page turns it off.
- ⚡ Switched on while already on its charger, the bot has no level to start from, so it shows ⚡ charging (no number) until even an empty battery would be full by then. A restart on the charger, an update say, carries on from its estimate.
- 🧩 For programs: while the bot charges, $battery is the estimate, or -1 when the level isn't known yet.

## 1.0.7.5e4ed1a — 2026-12-17
- Nunchuk on a tank: holding the stick now keeps the tank driving. Until a page changed it, the tank stopped itself 100 ms after every command, so the LED arrows showed but the tracks only twitched. Each Nunchuk move now carries its own 1 s stop time.
- Nunchuk Reverse driving / Reverse steering: Car and Tank each have their own pair, kept on the bot. /car and /tank share their ticks with the bot when they connect, and you can also set them on the main page under Info → Components → Wired controller.
- Nunchuk Z and C can now do something else, the same in every mode: nothing, a GPIO on while held (off when you let go), a GPIO on / off, or the front LEDs white / back to normal. Pick them on the main page under Info → Components → Wired controller.
- Holding stick down + Z + C for 1.5 s still opens the mode picker whatever Z and C are set to, and never fires their actions. A GPIO held on by Z or C turns off when you let go, open the picker or unplug the Nunchuk; one switched on stays on.
- For programs and the Python API: tank raw now takes an optional "ms" (1 to 5000), that move's own stop time, the same as car raw already has.

## 1.0.7.9a566f6 — 2026-12-17
- 🎬 Start every session with this now keeps the camera's look too: brightness, contrast, colour, exposure, gain and white balance. Press ☀️ Day (or set it your way), then 🎬, and every session starts like that instead of the bright built-in look. Saved before this update? Press 🎬 once more.
- 💡 The LED pin and number of LEDs are now kept on the bot and used from every start. Only the bot's admins can change them; players on a shared control can still use the LEDs. /car, /tank, the viewer and the Control Creator use the bot's setup instead of pushing their own.
- The bot now refuses an LED pin that can't drive LEDs (GPIO 0 is the BOOT button, plus the flash and USB pins) and more than 300 LEDs, and says why. When the bot refuses a command, the Control Creator now shows the bot's own reason.
- Control Creator: the video numbers now sit in a thin strip just above the picture instead of covering it, at every rotation. The strip also shows which camera the bot has (CAM: OV2640, OV5640…), and so does Camera Settings.
- Control Creator: the Toggle Switch shows its name and ON or OFF, and you can clear a button's label and type a new one without "Btn" jumping back in.
- New 📤 Command Button in the Control Creator: put one or more commands (like in /console) on one button, with a pause between them, your own text, colour and key. Players can press it but not change it, and the bot's 🛡️ limits apply to each command.
- Program Buttons load cloud programs reliably: the list no longer asks the cloud on every redraw, it shows once you're signed in, a failed load is tried again, and two Program Buttons on one layout each keep and run their own program.
- Control Creator: a new 🎨 group with 📝 Text to tell players how to play, ⬛ Shape for boxes, circles, lines and arrows, and 🖼️ Image for a picture, plus 🌄 a picture behind the whole layout. Players see them, but their taps go straight through to the controls.
- ⤓ Send to back / ⤒ Bring to front on every control. Pictures you pick are made small in your browser, and a layout too big for the cloud (over 500 KB) now says so when you save.

## 1.0.7.647b027 — 2026-12-16
- Wired controller: the mode picker now opens any time. Hold the stick down with Z and C for 1.5 s; whatever the bot drives stops at once. Let go, press Z until the top row shows your colour (blue Car, green Claw, red Tank), then C to save. Before, it only listened when the Nunchuk was found.
- Wired controller: Claw is now the mode for a bot that never picked one. A mode you already picked on the Nunchuk or on the Info page stays. Using the Nunchuk on a car? Pick Car once.
- 🤖 Auto picture is now in every camera setting: /car, /tank, /cam, /console and the viewer on the bot's own pages, plus the cloud camera and viewer pages. Pick 🤖 Auto and the bot picks the picture size and quality your connection really carries.
- On Wi-Fi, Auto starts with the best picture and steps down within seconds when your Wi-Fi can't keep up, aiming for about 12 frames a second. After 15 seconds of smooth video it tries a better picture again.
- While Auto is on, the Quality slider shows what the bot picked and is greyed out. Pick a size yourself to switch Auto off and get your own quality back.
- Each page remembers 🤖 Auto and asks for it again when it reconnects. While someone watches through the cloud, the cloud video's Auto picks the picture. If that session starts with a fixed picture, Auto goes off, and /car, /tank and /cam offer to switch it back on.

## 1.0.7.e6aa0d8 — 2026-12-16
- Safe servo homing: when the bot starts, its servos no longer jump to their first position at full speed. The bot remembers where each servo was left, even after a power cut, and walks it there slowly (pan / tilt back to 90°). On by default; the switch is on the bot's page → ℹ️ Info → 🦾 Servos.
- New for the cloud video: 🤖 Auto. Pick it as the resolution in the Control Creator's camera settings and the bot chooses the picture size and JPEG quality from what your internet really carries, aiming for about 8 frames a second. Choosing a size or quality yourself turns Auto off.
- When the internet is slow, the bot still makes the cloud video smaller to keep it moving, but now it tells you. The Control Creator's camera settings show what the bot really sends (like "📶 Bot sends q35, your setting q25"), and ↺ My setting puts yours back.
- Fixed: a quality or resolution change made while the cloud video was busy could be undone by the bot for the rest of the session. Your choice now always wins.
- New in the Control Creator: Camera Mode buttons (📺 Special) for your layouts. Use the ready-made Smooth, Sharp or Auto, or your own size, quality and look, with your own button text and hint. Players of a shared control can tap them too.
- The bot's owner can now choose the picture every cloud session starts with: set it up in the Control Creator's camera settings and tick 🎬 Start every session with this. Handy on a claw machine, where every turn is a new session. Otherwise sessions start at CIF, quality 25, as before.
- The video stats box in the Control Creator now also shows KB/s, KB per picture and the picture's size, so you can see what your connection carries.
- Day look: the picture no longer looks washed out. Day now puts the camera's exposure target back to normal.

## 1.0.7.1eeac6f — 2026-12-16
- Status faces are now on from the start, so the front LEDs show what the bot is doing right away. A bot where someone already saved an LED setting keeps what it had: turn them on or off on the 💡 LEDs page → 🚦 Status faces.
- The Wi-Fi faces (the blue and purple spinners, the red ✗ while the Wi-Fi stays lost) and the charging battery now only show while nothing else is on the LEDs. They no longer cover a face, drawing, colour or effect you put up, or LEDs you turned off.
- In Wi-Fi setup (the bot's own hotspot), the purple spinner also waits while a Nunchuk is plugged in, so you see the Nunchuk's mode picker. When the picker is done, the LEDs go back to your resting face or the status faces instead of going dark.
- Steering arrows: ⬅ and ➡ now also show while the car stands with its wheels turned, like when the Nunchuk's stick is pushed straight to the side, for up to 10 seconds after the wheels last move. Before, the green battery showed there when the bot was on USB.
- The quick ones still pop up over anything, then go: a red ✗ for 3 seconds when the Wi-Fi is lost, ✓ and a smile when someone connects, the battery for a few seconds when the bot lands on its charger, and the arrows while it drives.
- The LEDs' start-up blink now also runs with status faces on, and it ends on your resting face or the status faces instead of dark.

## 1.0.7.299753a — 2026-12-12
- New on the Tank page (/tank): 📷 Cam, a button under the video with the same quick camera settings as on the Car page: resolution, quality, Night / Day / Normal and your own 👤 User preset.
- Your browser remembers the resolution and quality you pick, and /car and /tank share them. If you already chose a higher resolution on /car, /tank now uses it too (before, it always started at 320×240).
- The camera settings on /car no longer blur or darken the page, so you see each change in the video as you make it. The ToF sensor's settings on /car and /tank leave the page clear now too. On a phone held sideways, the camera settings open next to the video instead of on top of it.
- Phones and narrow windows: the ▲ button and the tilt degrees under the video on /car and /tank are no longer cut off.
- Tank page on a phone held upright: the drive buttons now fill the rest of the screen, so REV is always in sight, and the ToF tab uses the whole space too.
- Fixed: on /car and /tank, the closed Settings panel left a shadow along the right edge of the page. On a phone it fell on the video.

## 1.0.7.e991913 — 2026-12-11
- Autofocus is now something you switch on. Most OV5640 cameras have no focus motor, and on those the bot used to keep "focusing" with nothing to focus. Now it treats every camera as fixed-focus, shows no focus controls and leaves the lens alone, until the bot's owner ticks "Autofocus camera": on the bot's /cam page it's at the end of the Camera section, on the cloud camera page it's in the 🎯 Focus card. The focus controls appear once it's on.
- Important if your camera has an autofocus module: after this update its autofocus is off. Tick "Autofocus camera" once and it works as before. Your manual lens number is kept. Not sure whether yours has one? Tick it and press 🔬 Test the lens.
- New: little − and + buttons next to the Gain and Exposure sliders, for fine tuning: Gain moves 1 at a time, Exposure 10. A tap works just like moving the slider, so Auto turns off. They're on /cam, the cloud camera page, the Control Creator's camera settings, /viewer and /console.

## 1.0.7.3e0fdb2 — 2026-12-11
- New: a 🔋 status face for charging. When the bot lands on its charger or docking station, the front LEDs show a green battery filling up for a few seconds, and while it stays there the battery shows whenever nothing else is on the LEDs. It's one of the status faces, so they need to be on (💡 LEDs page → 🚦 Status faces). To keep your resting face on the charger instead, untick "🔋 The battery while it charges" there. The battery is in the face lists too, so you can show it yourself.
- The bot now notices its charger within about 2 seconds instead of up to 30, so the ⚡ next to the battery and the battery face follow quickly. It goes by the battery voltage, the same as the ⚡: if the ⚡ shows while the bot sits on its dock, the battery face will too.
- Tank page (/tank): the info strip at the top now scrolls on a phone, the same as on the Car page, so you can reach Battery, Temp and the rest. On a wide screen the chips wrap onto a second row. The Battery chip shows ⚡ while charging, as on /car.

## 1.0.7.a781e33 — 2026-12-11
- New: your bot's own Wi-Fi, for a park or an event where there's no Wi-Fi to join. On the bot's page → 🔐 Security → 📶 The bot's own Wi-Fi, set a password of your own (8 to 63 letters, digits, spaces or ordinary symbols). From then on, when the bot starts and can't find its saved Wi-Fi, it opens a Wi-Fi named after the bot with that password. Join it and open http://192.168.4.1 for the bot's pages (no cloud while it's on).
- It goes back to your Wi-Fi by itself: half a minute after it opens, and then every minute while nobody is connected to it, it looks for your Wi-Fi and restarts onto it when it's there. If a phone stays connected to the bot at home, press "Go back to my Wi-Fi now" on the same card, or switch the bot off and on.
- Anyone who has that password can use and change the bot, the same as with the setup Wi-Fi. For a second lock, turn on Secure Local Mode on the same tab. Forgot the password? Press "Show the saved password" on the bot's page while you're on your Wi-Fi.
- Without a password of your own nothing changes: the bot never opens a Wi-Fi with 12345678 by itself. A factory reset removes your password, and the setup Wi-Fi uses 12345678 again.
- Fixed: scanning for Wi-Fi networks while the bot was already busy with its Wi-Fi could crash it. Now it says the bot's Wi-Fi is busy and to try again in a moment.

## 1.0.7.6f9aa79 — 2026-12-10
- New: a tank can drive its tracks with two continuous-rotation servos instead of DC motors, with no PCA9685 board. On the bot's Tank page (/tank) → ⚙ Settings → 🛞 Tracks, set "Driven by" to Continuous-rotation servos. The left track uses GPIO 3 and the right track GPIO 4 (the pan and tilt pins) unless you change them. The drive buttons, the Power slider, auto-stop, programs and the Nunchuk's stick drive them just like DC tracks.
- Each track has its own stop point, 85° to start with. If a track creeps when it should stand still, tap − or + (half a degree at a time) until it stops. Tick Reverse if a track runs the wrong way. If the top half of the Power slider all feels like the same speed, lower "Full speed at". The bot keeps these settings.
- Tilt is off while servos drive the tracks. The tilt slider, Q / E and the gamepad's tilt are off on /tank, and pan / tilt, servo commands and car steering on those two pins are refused with the reason.
- Only the bot's admins can change the track settings. With 🛡️ Limits on, each servo track is checked as a motor on its GPIO.
- Fixed: detaching a servo now really lets go of its pin. Before, the next servo given the same channel moved the old pin too.

## 1.0.7.0986141 — 2026-12-10
- New: a 💡 LEDs page for the front LEDs (on the bot's page → ℹ️ Info → 💡 LEDs). It shows a numbered drawing of the board, checks the wiring with Show F and says in plain words if the picture comes out upside down, mirrored or scrambled, and has the faces, letters, colours, effects and status faces in one place. The wiring and status-face settings moved there from /car and /tank.
- New: draw your own faces and keep them on the bot. On the 💡 LEDs page → 🎨 Draw your own, paint the boxes, give it a name and press 💾 Save on the bot (up to 24 drawings). They show under 🎨 My drawings on /car and /tank and in the Control Creator's Faces tab: tap one to show it, ✎ to change it, ✕ to delete it. The Programmer's Show Face step lists them too.
- The LEDs are much less bright now: they never go over 10 (of 255) unless you raise the limit on the 💡 LEDs page. A bot starts at 6; if you had saved a brighter setting, it starts at 10.
- Letters are blue unless you pick a colour, and some faces were redrawn to look more even (sad, creeper, love, surprised).
- Only the bot's admins can save, change or delete its drawings, or change the brightness limit, the wiring and the status faces. People using a shared control (like the claw machines) or visiting a public bot can still show faces and drawings and change colours.
- A saved program with a 🔁 Restart block can no longer trap the bot in a restart loop: if it restarts the bot 3 times in a row right after start-up, the bot stops starting it by itself. Save it again or clear it to turn it back on. The Programmer tells you when this has happened.

## 1.0.7.2392418 — 2026-12-10
- The JPEG quality slider on the bot's 🎛️ Custom page (/viewer) now goes the same way as the other pages: right for a better picture, left for smaller frames that move faster. The number next to it is still the camera's own (10 = best, 63 = smallest). The Control Creator's Camera Settings slider on the cloud site is flipped the same way.

## 1.0.7.2cdc656 — 2026-12-10
- Secure Local Mode: once you've signed in, the bot's other pages (Car, Tank, Camera and the rest) open without asking for the password again. The buttons on the ℹ️ Info page used to open the bot by its IP address, which your browser treats as a different site, so it didn't send your sign-in.
- Coming to the bot from another site (the cloud dashboard, a bookmark) now shows "Checking your sign-in…" for a moment instead of flashing the password box, then goes straight on to the page you wanted.
- Turning Secure Local Mode off now takes you back to http://yourbot.local by itself, instead of stopping on the sign-in page.
- New: let someone else open your secured bot over the cloud from their own browser. On the bot's page → 🔐 Security → 👥 Add someone else's browser, send them the invite link. They make their key and send you back a key code: paste it there, check the Key ID with them, then share the bot with them on the cloud dashboard.
- New: when you make a key on the cloud site you can tick Exportable. Then the key can be copied out of that browser later with the browser's developer tools. It's off unless you tick it; leave it off unless you need it.

## 1.0.7.441fbf9 — 2026-12-09
- Faces on the front board now show the right way round without ticking anything. The board's LED 1 is at the bottom left, so Upside down + Zig-zag is now the default (⚙ Settings → 🌈 RGB LED). Boxes you ticked before go back to this once; if your LEDs are wired differently, press Show F and tick them again.
- New: a Brightness slider next to Show F. It and the ☀ slider in the RGB panel show the bot's real brightness, and when you let go the bot keeps it, also after a restart. Unless you change it, the bot starts at 40 (of 255) as before.
- The Wii Nunchuk mode picker now lights the real top row of the front board.

## 1.0.7.e9208f9 — 2026-12-08
- Faces now work on any set of RGB LEDs, not only the 12-LED front board. On the bot's /car or /tank page → ⚙ Settings → 🌈 RGB LED → LED grid, type how many rows and columns your LEDs make (1–16 each). 3 rows × 4 columns is the front board and stays the default; for 3 LEDs in a row, type 1 × 3. The bot remembers it.
- The faces, letters and arrows are fitted to your grid, so on a small grid they're simpler. On 3 LEDs in a row, the happy face shows two eyes that blink, and the arrows and the Wi-Fi spinner run along the row. Letters need more than one row to read.
- Press Show F to check the wiring. On 3 LEDs in a row the two on the left should light (in a column, the top two). If the other end lights up, tick Mirror (Upside down for a column).
- Draw Pattern in the Programmer takes a picture of any size, with / between the rows: grid=#.# lights the two ends of 3 LEDs. Pictures made for the front board still work. In /blocks, the drawing block gets one box for each LED of your bot.

## 1.0.7.d91c19f — 2026-12-08
- New: drive your bot with a Wii Nunchuk plugged into its expansion port (GND, 3V3, SDA, SCL). Turn it on once: on the bot's page → ℹ️ Info → 🔧 Components → ⚙ Enable / Disable → 🎮 Wired controller, then press 🔄 Restart now. After that you can plug the Nunchuk in or out at any time. The Wired controller row shows ✅ Connected when the bot sees it.
- Car (the start mode): push the stick to drive and steer. Z and C move the tilt servo (pin 4) up and down.
- Claw: the stick moves the pan servo (pin 3) and the tilt servo (pin 4). Hold Z or C to run the motor on pins 43/44 forward or back.
- Tank: the stick drives the left and right treads (the PCA9685 must be on). Z and C move the tilt servo.
- To change the mode: hold the stick down and press Z and C while the bot starts, or while you plug the Nunchuk in, until the lights turn dim white. Let go. Press Z to pick a colour on the top row (blue = car, green = claw, red = tank), then C to save it: it blinks 3 times. You can also pick the mode in the Wired controller row on the Info page.
- The Nunchuk and people on the web can drive at the same time. Classic Controllers and fight pads aren't supported yet.

## 1.0.7.5464b2f — 2026-12-08
- New: faces on the 12 RGB LEDs of the front board (3 rows of 4). On the bot's /car or /tank page → 🌈 RGB → Faces, tap a face (happy, wink, love, sleepy, robot, ghost, cat, pumpkin and more), or type a few letters (A–Z) and press Show. Tick "In the colour above" to show them in the colour of the sliders.
- First time: ⚙ Settings → 🌈 RGB LED → Show F. If the F looks mirrored, upside down or scrambled, tick the boxes next to it until it's right. The bot remembers it.
- Status faces (same place, off until you tick them): a blue spinner while the bot looks for its Wi-Fi, a red ✗ when the Wi-Fi is lost, ✓ and a smile when someone connects, and arrows while the car or tank drives. You can also pick a resting face that shows when nothing else does.
- New blocks Show Face, Show Text and Draw Pattern in the Programmer and in /blocks, each with an example. They also run in programs saved on the bot (⭐ Save to ESP) and on Program Buttons in your custom controls (/viewer).
- In the cloud, the Control Creator's RGB control gets a 🙂 Faces tab, and the cloud Programmer gets the same blocks.
- Faces are made for the 12-LED front board: on a bot with fewer RGB LEDs they don't show properly yet.

## 1.0.7.5c38845 — 2026-12-08
- Camera page (/cam → ⚙ → Camera): with Auto gain or Auto exposure on, you can now click or drag the Gain or Exposure slider. Auto turns off by itself and the slider stays where you put it, so there's no need to untick Auto first.
- The cloud camera page and the Control Creator's Camera Settings work the same way.

## 1.0.7.f44c950 — 2026-12-08
- Fixed: a brand-new bot flashed with the Flash Download Tool could still start with MCP23008, PCA9685 and microSD on: data its factory demo firmware left behind made it look like a bot already in use. It now starts with only the camera on.
- Bots already in use keep their settings, as before.
- A bot that already got those parts switched on this way keeps them: turn them off on its page (ℹ️ Info → 🔧 Components → ⚙ Enable / Disable), then press 🔄 Restart now.

## 1.0.7.2f8a08c — 2026-12-07
- A new bot now starts with only the camera on. On its page → ℹ️ Info → 🔧 Components → ⚙ Enable / Disable, turn on the parts your bot has (MCP23008, PCA9685, Rangefinder, MPU6050, microSD), then press 🔄 Restart now.
- Bots already in use keep their settings: this update doesn't switch anything off.
- A factory reset (also holding BOOT for 3 s) now goes back to camera only too. If your bot uses a PCA9685 (tank, stepper, or servos and motors on its channels) or a microSD card, turn them on again afterwards.
- The ZRCar doesn't use a PCA9685. On a car set up before, you can turn it off: that also stops the "PCA9685 not found" message in its start-up log.

## 1.0.7.451ef0d — 2026-12-04
- New: Secure Local Mode. On the bot's page → 🔐 Security, slide "Enable Secure Local Mode" on, set a password and press Apply. After a short restart the bot's own pages only work over https, and every page asks for the password first. "Keep me signed in" remembers a browser for 30 days.
- The bot makes its own certificate, so the browser warns the first time: click Advanced → Continue. To stop the warning on a device, install the bot's certificate (🔐 Security → "stop the browser warning"); its fingerprint is shown there to check.
- Change the password or turn the mode off on the same card. Forgot the password? Hold the BOOT button for 3 s: that resets the bot, then you set up its Wi-Fi again.
- While it's on, scripts on your Wi-Fi that use http:// or ws://…:81 (Python SDK, ROS 2 demo) can't connect. The cloud works as before.
- 🔐 Security: confirming a browser key no longer shows the extra "Add this browser" and "Update now" buttons.

## 1.0.7.93d375a — 2026-12-03
- Autofocus cameras (OV5640): new Manual focus. Under Focus, pick Auto or Manual. In Manual you set the lens with a slider (0 = far, 727 = near) or − / +, and it stays there, also after photos and restarts. 🎯 Focus now in Manual finds the sharp point once and keeps it. Good for a camera that always looks at the same place, like a claw machine.
- Manual focus is on the bot's camera page (/cam → ⚙ → Camera), on the cloud camera page and in the Control Creator's Camera Settings.
- Camera page (/cam): the − / + buttons under Reverse tilt are now called Zoom. They run the bot's motor pins (for a zoom motor), not the camera's focus. Your saved choices stay.
- If the camera doesn't take a new resolution or quality, the pages now say so instead of "ok".

## 1.0.7.739c947 — 2026-12-01
- Fixed: if the camera stopped while the bot was low on memory, it couldn't start again until you restarted the bot. The bot now keeps the memory its camera needs.
- Fixed a rare stuck camera connection that also needed a restart.
- If the camera isn't running, the bot now says why: on its page (ℹ️ Info → 📷 Camera → Why) and on the cloud camera page and Control Creator.
- Autofocus cameras (OV5640): the bot now checks if the camera has a separate focus-motor chip. 🔬 Test the lens shows the result if the picture doesn't change. Use a printed page 10–15 cm away.
- The Info page no longer says "Autofocus on" while the camera is off.

## 1.0.7.6219884 — 2026-11-30
- All cameras: fixed the live video stopping after a photo when the bot was low on memory.
- Autofocus cameras (OV5640 modules): 🎯 Focus now now shows its real result — "✓ sharp" or "no clear sharp point". The "Focus command … not taken" line in the start-up log was a false alarm and is gone.
- New on the camera page (/cam → ⚙ → Camera) for autofocus cameras: 🔬 Test the lens moves the lens from far to near and back (about 10 s) and says whether it really moves. First point the camera at a printed page about 30 cm away and keep still.
- Good to know: with Autofocus on, the camera focuses again when the brightness or colours in the picture change — not when only the distance changes. Use 🎯 Focus now for that.
- Full-size photos on autofocus cameras now use the focus of the live video.
- The log no longer fills up while the camera page is open. Also fixed a rare case where the bot could restart while a lost camera was starting again.

## 1.0.7.63e390c — 2026-11-29
- New 🔐 Security tab on the bot's page: secure your bot so only your own browsers can open it over the cloud — not even a hacked cloud server could. Each browser holds a key that can't be copied out of it.
- To secure it: on the bot's Wi-Fi, open its page → 🔐 Security → Secure this bot. The cloud site makes this browser's key, then you come back to the bot's page to finish. Add up to 4 browsers, and remove them there too.
- A secured bot refuses every other cloud session — including people you shared it with and shared or public controls. The bot's own pages on your Wi-Fi always work.

## 1.0.7.dbede4f — 2026-11-29
- Autofocus cameras (OV5640 autofocus modules such as the FD5640): the camera now focuses by itself, and full-size photos focus before they are taken. Other cameras work exactly as before.
- Camera page (/cam) → ⚙ → Camera: an Autofocus switch, a 🎯 Focus now button and a live "✓ sharp / focusing…" status. Off: the lens stays where it is, and Focus now focuses once. The setting is saved on the bot.
- The bot's Info tab shows whether its camera has autofocus.
- OV5640 camera without a focus motor? Switch Autofocus off — full-size photos are then quicker.

## 1.0.7.d6a9bdc — 2026-11-29
- New 🛡️ Limits tab on the bot's page: rules for what the cloud may do with each pin — a servo's range and top speed, a motor's run time and power, which switches may be turned on. Only the bot's own page can set or delete them.
- With limits on, the bot checks every command from the cloud: a servo moving too fast is slowed down, a move past a limit stops at it, and anything else outside the rules is refused and listed on the Limits tab.
- While limits are on, the cloud can't change the bot's setup (pins, power settings, Wi-Fi, updates, restart, startup program). Stop and camera settings always work.
- Safer cloud sessions: a page can no longer give itself more access to the bot than you shared.

## 1.0.7.f6c3386 — 2026-11-28
- Camera page: tap to move, the info header and the focus and home buttons are now on by default, and the settings open only when you tap ⚙.

## 1.0.7.647a3c9 — 2026-11-27
- Clearer button order on the bot page: Camera, Car, Tank, Console, Programmer, Blocks, Custom ("Viewer" is now "Custom").
- The Custom page is only about your own control layout now: 3 short steps, and a hint when something is missing.
- Check for Updates: when your bot is up to date, it shows what's new in the version it runs.

## 1.0.7.d890e96 — 2026-11-25
- After an update, the bot's page tells you when the bot is back and which version it runs, instead of "Device Restarting..." forever.
- The new-firmware notice shows what's new in the update.
- If an update fails, the page says so instead of showing "Downloading..." forever.

## 1.0.7.868c49c — 2026-11-25
- Your bot's page now tells you when new firmware is out: a banner at the top and a dot on the 🔄 Update tab.

## 1.0.7.94a0993 — 2026-11-24
- Cloud video connects much more reliably, usually on the first try — also for the claw machine.
- Fixed cloud video losing data about every 15 minutes.
- Fixed a memory leak that could make the bot restart after about 10 cloud sessions.

## 1.0.7.a3a7605 — 2026-11-22
- /car: the camera tilt servo has its own pin (Settings → Tilt servo, GPIO 4 by default); the Servo tab no longer moves it.

## 1.0.7.bbae405 — 2026-11-21
- /cam: a Home button walks pan and tilt smoothly back to the middle.
- /cam: holding the focus buttons on a phone no longer opens the "Download image" menu.

## 1.0.7.cd3a8ea — 2026-11-21
- On a slow connection, cloud video keeps the size you picked and compresses harder instead of shrinking the picture.
- New default video size: CIF (400×296).
- Heat protection: from 85 °C the video frame rate is lowered until the chip cools down.
- Wi-Fi transmit power follows the signal strength (less heat when the router is close).

## 1.0.7.b440414 — 2026-11-21
- Long-distance cloud sessions no longer drop after 1–2 minutes.
- Safety: buttons that hold a motor or output (like the claw) release it by themselves if the connection drops.
