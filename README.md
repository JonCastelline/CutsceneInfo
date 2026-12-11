# CutsceneInfo

A Windower 4 addon for Final Fantasy XI that displays the active quest or mission name in a corner overlay when a cutscene or NPC event plays.

## Installation

1. Copy the `CutsceneInfo` folder into your Windower `addons` directory (`Windower4/addons/CutsceneInfo/`).
2. Load it in-game:
   ```
   //lua load cutsceneinfo
   ```

## Commands

All commands use `//cutsceneinfo`, `//csinfo`, or `//csi`:

- `//csi test` — Show a sample overlay so you can preview and drag it to your preferred corner.
- `//csi hide` — Hide the overlay.
- `//csi last` — Re-display the last seen `(Zone, Menu ID)` event (even if unmapped).
- `//csi unknown` — Toggle displaying unmapped `(Zone, Menu ID)` events (also updates immediately if mid-cutscene).
- `//csi log` — Toggle logging unmapped `(Zone, Menu ID)` events to `unknown_events.log` (enabled by default).
- `//csi pos <x> <y>` — Set the overlay position and save it.

## How It Works

- Listens for incoming NPC interaction/cutscene packets (`0x032`, `0x033`, `0x034`) and zone-in cutscene packets (`0x00A`).
- Matches `(Zone, Menu ID)` against `data/events.lua` (compiled from Chronicle's `progress/` dataset).
- Updates on chained events and hides automatically when leaving event status (`status == 4`).
