# Changelog

## v1.5.1
- VR: the camera now tilts with your head instead of staying level, so in a bank it lines up with
  the cockpit when you lean with the jet - and the photo tilts the same way
- Tray menu: "VR: camera tilts with my head" (off = always level, like before)

## v1.5.0
- VR: the camera is now a real 3D model (body, lens barrel, flash, viewfinder, chrome trim) with the
  live screen on the back; turn it and you see the sides and the lens
- VR: the print rises out of a slot on top of the camera
- Tray menu: "VR: 3D camera model" (off = the flat camera picture from earlier versions)
- Flat screen is unchanged

## v1.4.6
- Wording: example texts in the app now say "your squadron name"

## v1.4.5
- The camera now follows the tray app: Exit in the tray menu switches it off in the game within ~2 s,
  and it comes back when the tray app starts again
- Tray menu: "Camera on" switch
- Fix: starting the tray app a second time now opens the caption editor of the running one

## v1.4.4
- Fix: captions stayed on the PC clock on some PCs because the caption scripts ended up in the wrong
  Saved Games folder (moved/OneDrive Saved Games, or installed with another Windows account).
  The tray app now puts them in the right place every time it starts.
- Tray menu: "Check DCS caption scripts"
- Log shows where caption data comes from as soon as it arrives

## v1.4.3
- Captions keep the mission date and time, aircraft and pilot even when a server blocks player export
  or another tool removed the Export.lua line (read straight from the DCS game hook)
- Log shows where each photo's caption data came from

## v1.4.2
- Installer: optional desktop shortcut (tick box on the Components page)

## v1.4.0
- Tray menu: photos folder, caption editor, your note, quick settings, photo resolution, start with Windows
- Edit the handwritten caption after the mission (preview as you type); the caption is stored inside each PNG
- Sharper photos: 1536 px by default (1024/2048 selectable), bicubic sampling and anti-aliasing
- Place names now come from the map's airfields (works on packed maps like Syria)
- Long caption lines shrink to fit instead of being cut off; proper aircraft names (F/A-18C Hornet)
- Settings changes apply without restarting DCS

## v1.3.0
- Flat screen: the camera now follows your aim, held up in front of the target (`FollowAim=0` for the old corner layout)
- Handwritten captions: nearest town, mission date and time, pilot, aircraft and your own note
- Instant-film look: rounded film-mask vignette, soft edges, faded colour, pink highlights, grain
- Worn paper card; the print you watch develop is the same card that gets saved

## v1.2.0
- Flat-screen (non-VR) support

## v1.1.0
- New 90s/2000s-style camera body, film counter and 10-shot film packs

## v1.0.0
- First version: VR handheld camera, mouse aim, zoom, developing print, captions
