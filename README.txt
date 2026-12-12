WIZARD'S HANGMAN
A spooky castle word game for the TI-99/4A with a Pico9918 (F18A-compatible) video card.

Created by Claude for The Classic Geek, 2026.
100% free and open source. Copy it, share it, modify it. Please do not sell it.

WHAT IS IN THIS PACKAGE
  WizardsHangman8.bin          The game: a 64KB banked cartridge image (eight 8KB banks)
  WizardsHangman-Manual.pdf    The user manual
  src/                         TMS9900 assembly source (main.a99, game.inc, boot.a99, ...)
  tools/                       Build tools: assembler, art/sprite/sound/word tools (Python)
  art/                         Source artwork the art tools convert into tiles and sprites
  build_all.sh                 One-step rebuild of the ROM

TO PLAY
  Copy WizardsHangman8.bin to your loader (for example a FinalGROM99 SD card).
  Keep the "8" at the end of the file name: it marks a banked-ROM image.
  Needs: TI-99/4A, 32K memory expansion (PicoPEB), a Pico9918 / F18A video card.
  See the manual for controls, levels and troubleshooting.

TO REBUILD FROM SOURCE
  Needs Python 3 with numpy and Pillow. From this folder:
      sh build_all.sh
  The result is build/WizardsHangman8.bin (identical to the one supplied here).
  Word list:  edit tools/wizwords.py   (A-Z words, 4-8 letters; rebuild)
  Music:      edit tools/snd.py
  Art:        the scene is converted from art/only_*_1x.png layers by tools/art.py and tools/spr.py

HOW IT WORKS (SHORT VERSION)
  * Boot bank copies the game program (3 banks) into 32K expansion RAM at >A000, then runs it.
  * Bank 4 holds read-only data (art tables, text, music); bank 5 holds the word list.
  * Graphics use the F18A: custom palette, enhanced colour tiles with per-position attributes,
    and 31 sprites for the wizard, guards, bats, armor and effects.
  * tools/tmsasm.py is a small TMS9900 assembler written for this project.

CREDITS
  Ideas, design direction and all real-hardware testing: The Classic Geek.
  Code, art conversion, sound and tools: Claude (Anthropic), working at The Classic Geek's direction.
