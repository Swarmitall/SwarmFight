# SwarmFight

An original pixel-art fighter for [Ikemen GO](https://github.com/ikemen-engine/Ikemen-GO), a free MUGEN-compatible engine.

## Install on Windows

1. Press **Code > Download ZIP** on this page and unzip it.
2. Double-click `install.bat`. It downloads Ikemen GO from its official releases, adds the fighters and stage, and starts the game.
3. If Windows warns about the file, open `install.ps1` in Notepad to see what it does before you allow it.

By hand: copy the folders in `chars` and the files in `stages` into the same folders of your Ikemen GO. In `data/select.def`, add a line like `Rikuto, stages/SunsetShrine.def` for each fighter under `[Characters]`.

## Update

Double-click `update.bat`. It downloads the newest version into this folder, adds it to the game and starts it. Your Ikemen GO download is kept. Files you changed in this folder that also exist in the repo are overwritten.

## Fighters

| Name | Style | Ranged attack colour |
| --- | --- | --- |
| Rikuto | All-rounder | Orange |
| Shiori | Quick, with an ice blade | Blue |
| Gantetsu | Slow and heavy hitting | Green |
| Hayate | Fastest, lightest hits | Yellow |
| Vorrak | Giant crystal boss with the most life | Teal |
| Akagasa | Red samurai, hand-drawn sprites | Red |
| Aoyoru | Blue samurai, hand-drawn sprites | Blue |

Akagasa and Aoyoru use CC0 art by LuizMelo (see `art/CREDITS.md`).

Stage: Sunset Shrine.

## Controls (player 1, default keys)

Arrow keys move. Double-tap to dash. Hold back to block.

| Key | Move |
| --- | --- |
| A | Punch |
| S | Uppercut |
| Z | Light kick |
| X | Heavy kick |
| D, or down, down-forward, forward + A | ranged blast |
| C, or down, down-forward, forward + S | super (1 power bar) |

Down + punch or kick gives a crouch jab or a sweep. Punch and kick also work in the air.

Combo to try: **A, Z, X, D** (press each as the last one hits).

## Editing

The files are generated. Change `tools/roster.py` (colours and stats), `tools/make_fighters.py` (art, hitboxes), `tools/make_sprite_fighters.py` (the PNG fighters), `tools/make_code.py` (moves) or `tools/make_stage.py`, then run the `make_` scripts with Python 3 (the art scripts need Pillow).

## Status

Run in Ikemen GO 1.0.0 (Linux build). The Windows installer has not been run yet.
