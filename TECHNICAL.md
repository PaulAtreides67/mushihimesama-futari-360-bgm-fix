# Technical notes

For players, everything you need is in the [README](README.md).

## Why the music was late (and what the patch does)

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

The DLC holds only graphics and data (no code or sound), so it needs no patch.

## Command line

`python futari_bgm_fix.py "path\to\game folder"`

The patcher checks all 9 files (`default.xex` + 8 modules) before writing anything, keeps a `*.xex.bak` of every
original (never overwriting an existing backup), and writes the patched `.xex` files unencrypted and uncompressed
(larger files, normal for RGH/JTAG).

## Files

| File | Purpose |
|---|---|
| `futari_bgm_fix.py` | the patcher |
| `futari_bgm_fix.bat` | drag-and-drop launcher for Windows |
| `futari_bgm_fix.json` | patch data: per file, offset + length, SHA-1 of the original bytes, new bytes |
| `xexcommon.py`, `xexbuild.py`, `xexverify.py` | XEX2 unpack / rebuild / hash-chain check |

## Credits

XEX2 format details from the [xenia](https://github.com/xenia-project/xenia) project; the rebuilt `.xex`
layout follows xsdk's `elf2xex`.
