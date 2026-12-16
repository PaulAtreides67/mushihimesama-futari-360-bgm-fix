# Mushihimesama Futari (Xbox 360) – music timing fix

This patch makes the music in the Xbox 360 version of **Mushihimesama Futari** start on time.

Played from the disc, the game keeps the music in time, but it stutters briefly during play while the music catches up. Installed to the hard drive, it often starts songs late instead: the intro music, the stage music after you pick your shot type, the boss music, the stage-clear jingle, and the music after you unpause. After a long pause, the music can also cut out for about 2 seconds a moment after you resume.

With the patch, every song starts on time and the music no longer cuts out after a pause.

## What changes

| Without the patch | With the patch |
|---|---|
| Stage music starts late after you pick your shot type, and at each new stage | Starts on time |
| Boss music and the stage-clear jingle start late | Start on time |
| After unpausing, the music sometimes comes back late, or plays for a moment, stops and starts again | Comes back at once |
| After a pause of a minute or more, the music cuts out for 1–2 seconds soon after you resume | No cut-out |

Nothing else changes: gameplay, sound effects, voices and menus are exactly as before. Every mode is covered, including the DLC (Black Label). The DLC itself doesn't need patching.

Tested on a real console (RGH, game installed to the internal hard drive) over about a dozen test versions, on both an untouched copy of the game and a copy with epozzobon's training mod.

## What you need

- An **RGH/JTAG** Xbox 360 that runs the game from extracted files: a `default.xex` file and a `media` folder.
- **Your own copy of the game.** This download contains no game files. The patcher changes the files you already have. An untouched copy and a copy with epozzobon's training mod both work.
- A Windows PC with **Python 3** ([python.org](https://www.python.org/downloads/)). When you install it, tick **"Add python.exe to PATH"**.

## How to install

1. **First time only:** open Command Prompt, type `pip install pycryptodome` and press Enter.
2. Download `futari_bgm_fix-1.0.zip` from the [Releases](../../releases) page and unzip it.
3. Copy the game folder from your console to your PC.
4. Drag the game folder onto **`futari_bgm_fix.bat`**. Wait until it says `done`.
5. Copy `default.xex` and the `media\Module` folder back to your console, replacing the old ones.

That's it.

## If something goes wrong

- If one of your files isn't a version the patcher knows, it changes **nothing** and tells you which file is wrong.
- Running it a second time is safe. It just says "already patched".
- **To undo it:** your original files are kept next to the new ones, ending in `.xex.bak`. Rename them back to `.xex`.

## Credits

- Mushihimesama Futari © CAVE. This is an unofficial fan patch, not connected with CAVE or Microsoft.
- epozzobon's training mod for Futari is supported (not included here).
- Thanks to the [Xenia](https://github.com/xenia-project/xenia) project, whose work on Xbox 360 file formats made the patcher possible.

Why the music was late and how the patch fixes it, for developers: see [TECHNICAL.md](TECHNICAL.md).

## License

The patcher is free to use and share under the MIT license (see `LICENSE`). No game files are included.
