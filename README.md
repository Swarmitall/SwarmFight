# SwarmFight

An original pixel-art fighter for [Ikemen GO](https://github.com/ikemen-engine/Ikemen-GO), a free MUGEN-compatible engine.

## Install on Windows

1. Press **Code > Download ZIP** on this page and unzip it.
2. Double-click `install.bat`. It downloads Ikemen GO from its official releases, adds Rikuto and starts the game.
3. If Windows warns about the file, open `install.ps1` in Notepad to see what it does before you allow it.

By hand: copy `chars/Rikuto` into your Ikemen GO `chars` folder, then add the line `Rikuto` under `[Characters]` in `data/select.def`.

## Controls (player 1, default keys)

Arrow keys move. Double-tap to dash. Hold back to block.

| Key | Move |
| --- | --- |
| A | Punch |
| S | Uppercut |
| Z | Light kick |
| X | Heavy kick |
| D, or down, down-forward, forward + A | Ember Blast |
| C, or down, down-forward, forward + S | Inferno Super (1 power bar) |

Down + punch or kick gives a crouch jab or a sweep. Punch and kick also work in the air.

Combo to try: **A, Z, X, D** (press each as the last one hits).

## Editing

The character files are generated. Change `tools/make_rikuto.py` (art, hitboxes) or `tools/make_code.py` (moves, damage), then run both with Python 3 (the art script needs Pillow).

## Status

Rikuto has been run in Ikemen GO 1.0.0 (Linux build) against Kung Fu Man, both as a CPU fighter and with keyboard input. The Windows installer has not been run yet.
