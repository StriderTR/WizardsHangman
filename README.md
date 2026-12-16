# Wizard's Hangman

A spooky castle word game for the Texas Instruments TI-99/4A, made for the Pico9918 and F18A.

A wizard has been captured and stands on the gallows platform above a trapdoor. Guess the secret word one letter at a time. Every wrong guess sends him up one stair while the castle guards fire a bolt at him, and after 8 misses the trapdoor opens. Spell the word first and he is set free.

<p align="center"><img src="https://stridertr.github.io/ClassicGeekSoftware/wizards-hangman.png" alt="Wizard's Hangman screenshot"></p>

## Download

**[Get the latest release](https://github.com/StriderTR/WizardsHangman/releases/latest)**

Please see the PDF manual for detailed instructions.

## Features

- Four difficulty levels with 819 themed words: magic, spooky, medieval and legend
- An animated castle with flickering torches, bats, a cat and a moon
- Music, sound effects and a built-in help screen

## Requirements

- A Texas Instruments TI-99/4A
- A Pico9918 or other F18A-compatible video card
- **32K memory expansion** (a PicoPEB provides this)
- A loader that can load a 64K banked cartridge image, such as a FinalGROM99 or PicoPEB

The game is `WizardsHangman8.bin`. Keep the `8` at the end of the file name.

## Levels

| Key | Level | Word length |
|---|---|---|
| E | Easy | 4-5 letters |
| M | Medium | 5-6 letters |
| H | Hard | 6-7 letters |
| A | Advanced | 7-8 letters |

## Controls

| Key | Action |
|---|---|
| Any key | Continue from the title screen |
| E / M / H / A | Choose a level |
| A-Z | Guess a letter |
| Y / N | Play again / back to the level menu |
| FCTN+7 | Help screen |
| FCTN+M | Mute or unmute the in-game music |
| FCTN+= | Quit to the TI master title screen |

## Building from source

You need Python 3 with NumPy and Pillow. From the project folder, run:

```
sh build_all.sh
```

This writes `build/WizardsHangman8.bin`, the 64K cartridge image.

| File or folder | Contents |
|---|---|
| `src/` | TMS9900 assembly source |
| `tools/` | Assembler and the art, sprite, sound and word tools |
| `art/` | Source artwork converted into tiles and sprites |
| `build_all.sh` | One-step rebuild of the cartridge |

To change the word list, edit `tools/wizwords.py` (A-Z words, 4-8 letters) and rebuild.

## Changes

- **v1.1:** After you quit, the TI master menu now lists your loader (FinalGROM 99 or PicoPEB) and this game again, as it did before the first run. The game now switches back to the first ROM bank just before it quits. Nothing else changed.

## Credits

Ideas, design direction and real-hardware testing by **The Classic Geek**. Code, art conversion, sound and tools by Claude (Claude Sonnet 5.5), 2026.

Visit [The Classic Geek blog](https://theclassicgeek.blogspot.com) and the [Software Repository](https://stridertr.github.io/ClassicGeekSoftware/).

## License

Wizard's Hangman is 100% free and open source. You may copy, share and modify it. Please do not sell it.
