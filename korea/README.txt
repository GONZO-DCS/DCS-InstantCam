KOREA INSTANT CAM v1.0.1
A handheld instant camera for Korea. IL-2 Series - in VR and on a flat screen.
Independent fan-made tool, not affiliated with 1C Game Studios.
=====================================================================

WHAT IT DOES
  Raise a camera in the cockpit, aim it with the mouse, zoom, and take a
  photo. The print slides out and develops in front of you, and a framed
  copy with a handwritten caption is saved to disk.

REQUIREMENTS
  - Korea. IL-2 Series (DirectX 12)
  - VR: the game must run through OpenXR (not SteamVR/OpenVR mode)
  - Flat screen: the tray app (camera icon by the clock) must be running;
    it attaches the camera to the game a few seconds after the game window
    appears

CAMERA ON / OFF
  The camera works while the tray app (camera icon by the clock) is
  running. Tray menu > "Camera on" switches it off and on; Exit closes the
  tray app and switches the camera off in the game within ~2 seconds.
  (To keep the camera working without the tray app, set RequireTray=0 in
  the [Camera] section of InstantCam.ini.)

CONTROLS (defaults)
  Mouse 4 (side/back button) .... raise / lower the camera
  Move mouse .................... aim the camera
  Scroll wheel .................. zoom (24 - 200 mm)
  Left click .................... take the photo
  Middle click .................. recenter
  Right click ................... lower the camera
  While the camera is up, the game doesn't receive the mouse.
  Keyboard/HOTAS bindings: Saved Games\Korea Instant Cam\InstantCam.ini

TRAY MENU (right-click the camera icon by the clock)
  - Open photos folder / Edit photo captions
  - My pilot name on photos, My note on new photos
  - Flat screen: attach camera to the game (turn off to use VR only)
  - Follow aim, film packs, shutter sound, photo resolution
  - Start with Windows

CAPTIONS
  The game doesn't share flight data with add-ons, so prints show your PC's
  date and time, your pilot name and your note. Change the handwriting on
  any photo afterwards in the caption editor.

WHERE THE PHOTOS GO
  Saved Games\Korea Instant Cam\Photos   (newest also as Latest.png)

FOR TESTERS - PLEASE SEND THESE AFTER A FLIGHT
  Saved Games\Korea Instant Cam\InstantCam.log   (the camera)
  Saved Games\Korea Instant Cam\Tray.log         (flat-screen attach)
  and say: VR or flat screen, and what you saw.

GOOD TO KNOW
  - Try single player first. The flat-screen camera loads into the game
    the same way overlay tools do; if the game ever adds anti-cheat, turn
    off "Flat screen: attach camera to the game".
  - If the game is installed somewhere without "IL2Series" in the path,
    set PathContains= in InstantCam.ini to part of the game folder name.
  - Antivirus programs can be suspicious of tools that attach to games.
    The full source code is public on GitHub.
  - Zoom is digital: 24-85 mm is sharpest.

CREDITS
  Handwriting font: Shadows Into Light by Kimberly Geswein,
  SIL Open Font License (see ShadowsIntoLight-OFL.txt).
