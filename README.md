# Mushihimesama Futari (Xbox 360) – BGM timing fix

A patch for the Xbox 360 version of **Mushihimesama Futari** that makes the music start on time.
A disc copy of the game would play music on time, but introduce micro-stutters in game to allow the music stream to catch up.
Meanwhile, if the title is installed to the console's Hard Disk, the game often starts each track late: the introduction music,
stage music after the shot select, boss music, the stage-clear jingle, music after unpausing. 
After a long pause, the music can also drop out for about 2 seconds a moment after you resume.

The patch is for **RGH/JTAG/softmod consoles** running the game from extracted files (a `default.xex` and a `media` folder).
Only you can make the patched files, from your own copy of the game: this repository contains no game data.

## Installation

### What you need

- A Windows PC with **Python 3** ([python.org](https://www.python.org/downloads/)). When you install it, tick
  **"Add python.exe to PATH"**.
- Your game's files (the folder with `default.xex` and `media`). A stock copy or one with epozzobon's training mod
  both work.

### Steps

1. **One time only:** open Command Prompt and type `pip install pycryptodome`, then press Enter.
2. Download `futari_bgm_fix-1.0.zip` from the [Releases](../../releases) page and unzip it.
3. Copy the game folder from your console to your PC.
4. Drag the game folder onto **`futari_bgm_fix.bat`**. Wait until it says `done`.
5. Copy `default.xex` and the `media\Module` folder back to the console, replacing the old ones.

That's it. The DLC needs no patch.

### If something goes wrong

- If a file isn't a version the patcher recognises, it changes **nothing** and tells you which file.
- Running it twice is safe: it says "already patched".
- **To undo:** the originals are saved next to the patched files as `.xex.bak`. Rename them back to `.xex`.

## What changes in game

| Before (stock 360) | After the patch |
|---|---|
| Stage music starts late after the shot select / at each stage start | Starts on time |
| Boss music and the stage-clear jingle start late | Start on time |
| After unpausing, the music sometimes restarts late, or plays a moment, stops and comes back | Resumes at once |
| After a pause of a minute or more, the music stalls for 1–2 s a moment after you resume | No stall |
| — | No other change: gameplay, sound effects, voices and menus are untouched |

All modes, including DLC, are covered. 
The DLC itself needs no patch (it holds only graphics and data, no code or sound).

Tested on real hardware (RGH, internal HDD) over about a dozen test builds, both on a stock copy and on a copy with
epozzobon's training mod.

## Technical details

### Why the music was late (and what the patch does)

The game streams its music from `media\Sound\BGM.xwb` (an XACT3 streaming wave bank) and loads it at two levels.

**1. Tracks were played "cold" (8 game modules, `media\Module\*.xex`).**
Each time a song starts, the stock game destroys the previous music cue and calls `Play` on a cue it has never
*prepared*. For a streaming cue, that means XACT has to open the stream and fill its first buffer from disk first,
while the game is also loading the next stage. That is the delay you hear, and why it varies from one start to the next.

The patch adds a small piece of code to each of the 8 modules that keeps **prepared cues ready**:
- At module start it prepares the cues needed first (select music, stage 1, stage clear, game over).
- When a song plays, the patch plays the already-prepared cue, then prepares a spare copy of it (for unpausing and
  replays) plus the next likely songs (stage music, boss, clear…), a couple at a time, at moments that don't block
  the game. Preparing every song at once, or a cold prepare right on the title → mode-select change, caused hitches
  of up to 2.7 s during testing, so the patch avoids both.
- When you quit back to the title, it checks that the held cues are still valid and prepares any that aren't (the
  game's quit path invalidates them).
- If a prepared cue is ever unavailable, it falls back to the game's own behaviour.

**2. The hard drive goes to sleep during long pauses (`default.xex`).**
While the game is paused, nothing reads `BGM.xwb`, and the console's drive goes idle within about 10 seconds.
On resume, the music plays the second or so still in its buffer, then the next stream read waits ~1.2 s for the
drive to come back. The music stalls until it arrives. The stock game does this too.

The patch starts one background thread when the game starts. Every second it reads 4 KB from `BGM.xwb` (a
different spot each time, bypassing the cache), so the drive never idles. The thread only sleeps and reads. It runs
apart from the game thread, so a slow read can never stall the game.

Patch sites, caves and the exact bytes are listed in `futari_bgm_fix.json` (image offsets in the
unpacked `.xex` images). `default.xex` also still contains a few counters left over from the diagnostic builds.
They only store numbers in unused memory and change nothing.

### Command line

`python futari_bgm_fix.py "path\to\game folder"`

The patcher checks all 9 files (`default.xex` + 8 modules) before writing anything, keeps a `*.xex.bak` of every
original (never overwriting an existing backup), and writes the patched `.xex` files unencrypted and uncompressed
(larger files, normal for RGH/JTAG).

### Files

| File | Purpose |
|---|---|
| `futari_bgm_fix.py` | the patcher |
| `futari_bgm_fix.bat` | drag-and-drop launcher for Windows |
| `futari_bgm_fix.json` | patch data: per file, offset + length, SHA-1 of the original bytes, new bytes |
| `xexcommon.py`, `xexbuild.py`, `xexverify.py` | XEX2 unpack / rebuild / hash-chain check |

## Credits

- XEX2 format details from the [xenia](https://github.com/xenia-project/xenia) project; the rebuilt `.xex`
  layout follows xsdk's `elf2xex`.
- epozzobon's training mod for Futari 360 is supported as a base (not included).
- Mushihimesama Futari © CAVE. This is an unofficial fan patch, not affiliated with CAVE or Microsoft.

## License

MIT for the code in this repository (see `LICENSE`). No game files are included or distributed.
