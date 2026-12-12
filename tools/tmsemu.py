#!/usr/bin/env python3
"""
tmsemu.py - minimal TI-99/4A emulator for testing Texas Hangman.
 - TMS9900 CPU, banked cartridge ROM (non-inverted or inverted), 32K RAM
 - TMS9918A/F18A-lite VDP (Graphics II + sprites, F18A unlock + palette), PNG output
 - TMS9919 sound-write log, CRU keyboard matrix (columns 0-5)
 - virtual time: polling the VDP status register warps to the next frame
"""
import sys
from PIL import Image

L, A, E, C, O, P, X = 0x8000, 0x4000, 0x2000, 0x1000, 0x0800, 0x0400, 0x0200

TI_PALETTE = [(0, 0, 0), (0, 0, 0), (33, 200, 66), (94, 220, 120), (84, 85, 237), (125, 118, 252),
              (212, 82, 77), (66, 235, 245), (252, 85, 84), (255, 121, 120), (212, 193, 84),
              (230, 206, 128), (33, 176, 59), (201, 91, 186), (204, 204, 204), (255, 255, 255)]

# keyboard matrix from the proven demo scanner: [col][row]
KEYTAB = [
    "=" + " " + "\r" + "\0\0\0\0\0",
    ".LO92SWX", ",KI83DEC", "MJU74FRV", "NHY65GTB", "/;P01AQZ"]


class VDP:
    def __init__(self):
        self.vram = bytearray(0x4000)
        self.reg = [0] * 64
        self.addr = 0
        self.latch = None
        self.read_ahead = 0
        self.status = 0
        self.f18a = False
        self.unlock_seq = 0
        self.pal = [0] * 64
        self.dpm = False
        self.pal_idx = 0
        self.pal_half = None
        self.pal_writes = 0

    def write_data(self, v):
        self.latch = None
        if self.dpm:
            if self.pal_half is None:
                self.pal_half = v
            else:
                self.pal[self.pal_idx] = ((self.pal_half & 0xF) << 8) | v
                self.pal_idx += 1
                self.pal_half = None
                self.pal_writes += 1
                if self.pal_idx >= 64:
                    self.dpm = False
            return
        self.vram[self.addr & 0x3FFF] = v
        self.addr = (self.addr + 1) & 0x3FFF

    def read_data(self):
        self.latch = None
        v = self.read_ahead
        self.read_ahead = self.vram[self.addr & 0x3FFF]
        self.addr = (self.addr + 1) & 0x3FFF
        return v

    def write_addr(self, v):
        if self.latch is None:
            self.latch = v
            return
        lo = self.latch
        self.latch = None
        if v & 0x80:
            self.write_reg(v & 0x3F, lo)
        else:
            self.addr = ((v & 0x3F) << 8) | lo
            if not (v & 0x40):
                self.read_ahead = self.vram[self.addr]
                self.addr = (self.addr + 1) & 0x3FFF

    def write_reg(self, r, v):
        if r == 57:
            if v == 0x1C:
                self.unlock_seq += 1
                if self.unlock_seq >= 2:
                    self.f18a = True
            else:
                self.unlock_seq = 0
            self.reg[r] = v
            return
        self.reg[r] = v
        if r == 47 and self.f18a:
            self.dpm = bool(v & 0x80)
            self.pal_idx = v & 0x3F
            self.pal_half = None

    def read_status(self):
        self.latch = None
        if self.f18a and (self.reg[15] & 0xF) == 1:
            return 0xE0
        s = self.status
        self.status &= 0x1F
        return s

    # ---------------- rendering ----------------
    def color(self, idx):
        if self.f18a and self.pal_writes:
            w = self.pal[idx]
            return (((w >> 8) & 15) * 17, ((w >> 4) & 15) * 17, (w & 15) * 17)
        return TI_PALETTE[idx]

    def render(self):
        r = self.reg
        bitmap = bool(r[0] & 2)
        W, H = 256, 192
        img = Image.new('RGB', (W, H), self.color(r[7] & 15) if (r[7] & 15) else (0, 0, 0))
        px = img.load()
        bd = r[7] & 15
        if not (r[1] & 0x40):
            return img, 0
        nt = (r[2] & 0x0F) * 0x400
        if bitmap:
            ct = 0x2000 if r[3] & 0x80 else 0
            pt = 0x2000 if r[4] & 4 else 0
            pmask = ((r[4] & 3) << 11) | 0x7FF
            cmask = ((r[3] & 0x7F) << 6) | 0x3F
            for row in range(24):
                for col in range(32):
                    name = self.vram[nt + row * 32 + col]
                    base = ((row >> 3) << 11) | (name << 3)
                    for ln in range(8):
                        pb = self.vram[pt + ((base | ln) & pmask)]
                        cb = self.vram[ct + ((base | ln) & cmask)]
                        fg, bg = cb >> 4, cb & 15
                        fc = self.color(fg) if fg else self.color(bd)
                        bc = self.color(bg) if bg else self.color(bd)
                        y = row * 8 + ln
                        for b in range(8):
                            px[col * 8 + b, y] = fc if (pb >> (7 - b)) & 1 else bc
        # sprites
        sa = (r[5] & 0x7F) * 0x80
        sp = (r[6] & 7) * 0x800
        big = bool(r[1] & 2)
        size = 16 if big else 8
        sprites = []
        for i in range(32):
            y = self.vram[sa + i * 4]
            if y == 0xD0:
                break
            x = self.vram[sa + i * 4 + 1]
            n = self.vram[sa + i * 4 + 2]
            c = self.vram[sa + i * 4 + 3]
            if c & 0x80:
                x -= 32
            y = y + 1
            if y > 0xE0:
                y -= 256
            sprites.append((i, x, y, n, c & 15))
        linecount = [0] * 256
        over = 0
        placed = {}
        for (i, x, y, n, c) in sprites:
            if big:
                n &= 0xFC
            for ly in range(size):
                yy = y + ly
                if not 0 <= yy < H:
                    continue
                if linecount[yy] >= 4 and not (self.f18a and False):
                    over += 1
                    continue
                linecount[yy] += 1
                for lx in range(size):
                    if big:
                        off = n * 8 + (lx // 8) * 16 + ly
                        if ly >= 8:
                            off = n * 8 + (lx // 8) * 16 + ly
                        bit = self.vram[sp + n * 8 + (16 if lx >= 8 else 0) + ly] >> (7 - (lx & 7)) & 1
                    else:
                        bit = self.vram[sp + n * 8 + ly] >> (7 - lx) & 1
                    xx = x + lx
                    if bit and c and 0 <= xx < W and (xx, yy) not in placed:
                        placed[(xx, yy)] = 1
                        px[xx, yy] = self.color(c)
        return img, over


class Machine:
    def __init__(self, rom=None, nbanks=1, inverted=False):
        self.ram = bytearray(65536)     # flat; cart/IO handled in rb/wb
        self.rom = rom or b''
        self.nbanks = nbanks
        self.inverted = inverted
        self.bank = 0
        self.vdp = VDP()
        self.wp = 0
        self.pc = 0
        self.st = 0
        self.frame = 0
        self.icount = 0
        self.frame_len = 12000
        self.next_frame = self.frame_len
        self.sound = []
        self.keys = set()
        self.colsel = 0
        self.key_events = []     # (frame, 'down'/'up', char)
        self.on_frame = None
        self.halt = False
        self.pcs = set()
        self.trace = False
        self.cart = bytearray(0x2000)
        self.load_bank(0)
        # console ROM stub: reset vector
        self.ram[0:4] = bytes([0x83, 0x00, 0x00, 0x00])

    def load_bank(self, n):
        n %= max(1, self.nbanks)
        self.bank = n
        if self.rom:
            self.cart = self.rom[n * 0x2000:(n + 1) * 0x2000]

    # ---- memory ----
    def rb(self, a):
        a &= 0xFFFF
        if a < 0x6000:
            return self.ram[a]
        if a < 0x8000:
            return self.cart[a - 0x6000] if len(self.cart) > a - 0x6000 else 0
        if a < 0x8400:
            return self.ram[0x8000 + (a & 0xFF)]
        if 0x8800 <= a < 0x8C00:
            if a & 2:
                return self.vdp.read_status()
            return self.vdp.read_data()
        if a < 0xA000:
            return 0
        return self.ram[a]

    def wb(self, a, v):
        a &= 0xFFFF
        v &= 0xFF
        if a < 0x6000:
            if a >= 0x2000:
                self.ram[a] = v
            return
        if a < 0x8000:
            if self.rom:
                b = (a >> 1) & (self.nbanks - 1)
                if self.inverted:
                    b = (self.nbanks - 1) - b
                self.load_bank(b)
            return
        if a < 0x8400:
            self.ram[0x8000 + (a & 0xFF)] = v
            return
        if 0x8400 <= a < 0x8800:
            self.sound.append((self.frame, v))
            return
        if 0x8C00 <= a < 0x9000:
            if a & 2:
                self.vdp.write_addr(v)
            else:
                self.vdp.write_data(v)
            return
        if a < 0xA000:
            return
        self.ram[a] = v

    def rw(self, a):
        a &= 0xFFFE
        if 0x8800 <= a < 0x9000:
            hi = self.rb(a)
            return (hi << 8) | self.rb(a + 1)
        return (self.rb(a) << 8) | self.rb(a + 1)

    def ww(self, a, w):
        a &= 0xFFFE
        self.wb(a, w >> 8)
        self.wb(a + 1, w & 0xFF)

    # ---- CRU / keyboard ----
    def cru_write(self, bit, val):
        if 18 <= bit <= 20:
            m = 1 << (bit - 18)
            self.colsel = (self.colsel & ~m) | (m if val else 0)

    def cru_read(self, bit):
        if 3 <= bit <= 10:
            row = bit - 3
            pressed = (self.colsel, row) in self.keys
            return 0 if pressed else 1
        return 1

    def key_pos(self, ch):
        ch = ch.upper() if len(ch) == 1 else ch
        if ch == 'FCTN':
            return (0, 4)
        if ch == 'SHIFT':
            return (0, 5)
        if ch == 'CTRL':
            return (0, 6)
        for c, s in enumerate(KEYTAB):
            i = s.find(ch)
            if i >= 0 and ch != '\0':
                return (c, i)
        return None

    # ---- CPU helpers ----
    def ea(self, t, r, byte):
        if t == 0:
            return (self.wp + 2 * r) & 0xFFFF
        rv = self.rw(self.wp + 2 * r)
        if t == 1:
            return rv
        if t == 2:
            a = self.rw(self.pc)
            self.pc = (self.pc + 2) & 0xFFFF
            return (a + (rv if r else 0)) & 0xFFFF
        a = rv
        self.ww(self.wp + 2 * r, rv + (1 if byte else 2))
        return a

    def setst(self, v, byte):
        mask = 0xFF if byte else 0xFFFF
        sign = 0x80 if byte else 0x8000
        v &= mask
        st = self.st & ~(L | A | E)
        if v:
            st |= L
            if not v & sign:
                st |= A
        else:
            st |= E
        self.st = st
        if byte:
            par = bin(v).count('1') & 1
            self.st = (self.st & ~P) | (P if par else 0)

    def step(self):
        self.icount += 1
        pc0 = self.pc
        w = self.rw(self.pc)
        self.pc = (self.pc + 2) & 0xFFFF
        op = w >> 12
        if op >= 4:
            byte = bool(w & 0x1000) if op not in (4, 6, 8, 0xA, 0xC, 0xE) else False
            byte = op in (5, 7, 9, 0xB, 0xD, 0xF)
            sa = self.ea((w >> 4) & 3, w & 15, byte)
            da = self.ea((w >> 10) & 3, (w >> 6) & 15, byte)
            base = op & ~1 if byte else op
            if byte:
                s = self.rb(sa)
                d = self.rb(da)
                if op == 0xD:       # MOVB
                    self.wb(da, s)
                    self.setst(s, True)
                elif op == 0x9:     # CB
                    self.cmp(s, d, True)
                elif op in (0xB, 0x7):  # AB, SB
                    if op == 0xB:
                        r = d + s
                        c = r > 0xFF
                        ov = ((s ^ r) & (d ^ r) & 0x80) != 0
                    else:
                        r = d - s
                        c = d >= s
                        ov = ((s ^ d) & (d ^ r) & 0x80) != 0
                    self.wb(da, r)
                    self.setst(r, True)
                    self.st = (self.st & ~(C | O)) | (C if c else 0) | (O if ov else 0)
                elif op == 0x5:     # SZCB
                    r = d & ~s & 0xFF
                    self.wb(da, r)
                    self.setst(r, True)
                else:               # SOCB
                    r = d | s
                    self.wb(da, r)
                    self.setst(r, True)
            else:
                s = self.rw(sa)
                d = self.rw(da)
                if op == 0xC:
                    self.ww(da, s)
                    self.setst(s, False)
                elif op == 0x8:
                    self.cmp(s, d, False)
                elif op in (0xA, 0x6):
                    if op == 0xA:
                        r = d + s
                        c = r > 0xFFFF
                        ov = ((s ^ r) & (d ^ r) & 0x8000) != 0
                    else:
                        r = d - s
                        c = d >= s
                        ov = ((s ^ d) & (d ^ r) & 0x8000) != 0
                    self.ww(da, r)
                    self.setst(r, False)
                    self.st = (self.st & ~(C | O)) | (C if c else 0) | (O if ov else 0)
                elif op == 0x4:
                    r = d & ~s & 0xFFFF
                    self.ww(da, r)
                    self.setst(r, False)
                else:
                    r = d | s
                    self.ww(da, r)
                    self.setst(r, False)
            return
        h = w >> 8
        if 0x10 <= h <= 0x1F:
            disp = w & 0xFF
            if disp > 127:
                disp -= 256
            if h >= 0x1D:
                bit = (self.rw(self.wp + 24) >> 1) + disp
                if h == 0x1D:
                    self.cru_write(bit, 1)
                elif h == 0x1E:
                    self.cru_write(bit, 0)
                else:
                    self.st = (self.st & ~E) | (E if self.cru_read(bit) else 0)
                return
            st = self.st
            cond = {0x10: True, 0x11: not (st & A) and not (st & E), 0x12: not (st & L) or bool(st & E),
                    0x13: bool(st & E), 0x14: bool(st & L) or bool(st & E), 0x15: bool(st & A),
                    0x16: not (st & E), 0x17: not (st & C), 0x18: bool(st & C), 0x19: not (st & O),
                    0x1A: not (st & L) and not (st & E), 0x1B: bool(st & L) and not (st & E),
                    0x1C: bool(st & P)}[h]
            if cond:
                self.pc = (self.pc + disp * 2) & 0xFFFF
            return
        if op in (2, 3):
            n = (w >> 10) & 0xF
            if w & 0xF800 == 0x3000:      # LDCR / STCR
                cnt = (w >> 6) & 15 or 16
                byte = cnt <= 8
                sa = self.ea((w >> 4) & 3, w & 15, byte)
                base = self.rw(self.wp + 24) >> 1
                if w & 0x0400 == 0:       # LDCR
                    v = self.rb(sa) if byte else self.rw(sa)
                    self.setst(v, byte) if True else None
                    for i in range(cnt):
                        self.cru_write(base + i, (v >> i) & 1)
                else:
                    v = 0
                    for i in range(cnt):
                        v |= self.cru_read(base + i) << i
                    if byte:
                        self.wb(sa, v)
                    else:
                        self.ww(sa, v)
                    self.setst(v, byte)
                return
            sa = self.ea((w >> 4) & 3, w & 15, False)
            r = (w >> 6) & 15
            s = self.rw(sa)
            rr = self.wp + 2 * r
            if n == 8:        # COC
                self.st = (self.st & ~E) | (E if (s & ~self.rw(rr)) & 0xFFFF == 0 else 0)
            elif n == 9:      # CZC
                self.st = (self.st & ~E) | (E if (s & self.rw(rr)) == 0 else 0)
            elif n == 0xA:    # XOR
                v = (self.rw(rr) ^ s) & 0xFFFF
                self.ww(rr, v)
                self.setst(v, False)
            elif n == 0xE:    # MPY
                v = s * self.rw(rr)
                self.ww(rr, v >> 16)
                self.ww(rr + 2, v & 0xFFFF)
            elif n == 0xF:    # DIV
                hi = self.rw(rr)
                if s <= hi:
                    self.st |= O
                else:
                    n32 = (hi << 16) | self.rw(rr + 2)
                    self.ww(rr, n32 // s)
                    self.ww(rr + 2, n32 % s)
                    self.st &= ~O
            else:
                raise RuntimeError('XOP not supported at %04X' % pc0)
            return
        if op == 0:
            if 0x0800 <= w < 0x0C00:
                r = w & 15
                cnt = (w >> 4) & 15
                if cnt == 0:
                    cnt = self.rw(self.wp) & 15 or 16
                a = self.wp + 2 * r
                v = self.rw(a)
                kind = (w >> 8) & 3
                c = 0
                ov = False
                if kind == 0:     # SRA
                    s = v - 0x10000 if v & 0x8000 else v
                    c = (s >> (cnt - 1)) & 1
                    v = (s >> cnt) & 0xFFFF
                elif kind == 1:   # SRL
                    c = (v >> (cnt - 1)) & 1
                    v >>= cnt
                elif kind == 2:   # SLA
                    sgn = v & 0x8000
                    for _ in range(cnt):
                        c = (v >> 15) & 1
                        v = (v << 1) & 0xFFFF
                        if (v & 0x8000) != sgn:
                            ov = True
                else:             # SRC
                    cnt &= 15
                    v = ((v >> cnt) | (v << (16 - cnt))) & 0xFFFF
                    c = (v >> 15) & 1
                self.ww(a, v)
                self.setst(v, False)
                self.st = (self.st & ~(C | O)) | (C if c else 0) | (O if ov else 0)
                return
            k = w >> 6
            if 0x10 <= k <= 0x1D:
                sa = self.ea((w >> 4) & 3, w & 15, False)
                if k == 0x10:     # BLWP
                    nw = self.rw(sa)
                    npc = self.rw(sa + 2)
                    ow, opc, ost = self.wp, self.pc, self.st
                    self.wp = nw
                    self.ww(nw + 26, ow)
                    self.ww(nw + 28, opc)
                    self.ww(nw + 30, ost)
                    self.pc = npc
                elif k == 0x11:
                    self.pc = sa
                elif k == 0x13:
                    self.ww(sa, 0)
                elif k == 0x1C:
                    self.ww(sa, 0xFFFF)
                elif k == 0x1A:   # BL
                    self.ww(self.wp + 22, self.pc)
                    self.pc = sa
                elif k == 0x1B:   # SWPB
                    v = self.rw(sa)
                    self.ww(sa, ((v & 0xFF) << 8) | (v >> 8))
                elif k == 0x12:
                    ins = self.rw(sa)
                    raise RuntimeError('X not supported at %04X' % pc0)
                else:
                    v = self.rw(sa)
                    if k == 0x14:   # NEG
                        r = (-v) & 0xFFFF
                        self.ww(sa, r)
                        self.setst(r, False)
                        self.st = (self.st & ~(C | O)) | (O if v == 0x8000 else 0)
                    elif k == 0x15:  # INV
                        r = (~v) & 0xFFFF
                        self.ww(sa, r)
                        self.setst(r, False)
                    elif k == 0x1D:  # ABS
                        r = v if not v & 0x8000 else (-v) & 0xFFFF
                        self.setst(v, False)
                        self.ww(sa, r)
                        self.st = (self.st & ~(C | O)) | (O if v == 0x8000 else 0)
                    else:           # INC INCT DEC DECT
                        delta = {0x16: 1, 0x17: 2, 0x18: -1, 0x19: -2}[k]
                        r = v + delta
                        self.ww(sa, r)
                        res = r & 0xFFFF
                        self.setst(res, False)
                        if delta > 0:
                            c = r > 0xFFFF
                            ov = (v & 0x8000) == 0 and (res & 0x8000) != 0
                        else:
                            c = v >= -delta
                            ov = (v & 0x8000) != 0 and (res & 0x8000) == 0
                        self.st = (self.st & ~(C | O)) | (C if c else 0) | (O if ov else 0)
                return
            k = w >> 5
            if k in (0x10, 0x11, 0x12, 0x13, 0x14):
                r = w & 15
                imm = self.rw(self.pc)
                self.pc = (self.pc + 2) & 0xFFFF
                a = self.wp + 2 * r
                v = self.rw(a)
                if k == 0x10:
                    self.ww(a, imm)
                    self.setst(imm, False)
                elif k == 0x11:
                    res = v + imm
                    c = res > 0xFFFF
                    ov = ((imm ^ res) & (v ^ res) & 0x8000) != 0
                    self.ww(a, res)
                    self.setst(res, False)
                    self.st = (self.st & ~(C | O)) | (C if c else 0) | (O if ov else 0)
                elif k == 0x12:
                    res = v & imm
                    self.ww(a, res)
                    self.setst(res, False)
                elif k == 0x13:
                    res = v | imm
                    self.ww(a, res)
                    self.setst(res, False)
                else:
                    self.cmp(v, imm, False, left_is_src=True)
                return
            if k == 0x15:
                self.ww(self.wp + 2 * (w & 15), self.wp)
                return
            if k == 0x16:
                self.ww(self.wp + 2 * (w & 15), self.st)
                return
            if k in (0x17, 0x18):
                imm = self.rw(self.pc)
                self.pc = (self.pc + 2) & 0xFFFF
                if k == 0x17:
                    self.wp = imm
                else:
                    self.st = (self.st & ~0xF) | (imm & 0xF)
                return
            if (w & 0xFFE0) == 0x0380:     # RTWP
                self.st = self.rw(self.wp + 30)
                self.pc = self.rw(self.wp + 28)
                self.wp = self.rw(self.wp + 26)
                return
            if (w & 0xFFE0) in (0x0340, 0x0360, 0x03A0, 0x03C0, 0x03E0):
                return
        raise RuntimeError('illegal opcode %04X at %04X' % (w, pc0))

    def cmp(self, s, d, byte, left_is_src=False):
        mask = 0xFF if byte else 0xFFFF
        sg = 0x80 if byte else 0x8000
        st = self.st & ~(L | A | E)
        if s == d:
            st |= E
        else:
            if s > d:
                st |= L
            ss = s - (mask + 1) if s & sg else s
            dd = d - (mask + 1) if d & sg else d
            if ss > dd:
                st |= A
        self.st = st
        if byte:
            self.st = (self.st & ~P) | (P if bin(s).count('1') & 1 else 0)

    # ---- running ----
    def poll_frame(self):
        """called when the status register is read: warp to the next frame."""
        v = self.vdp
        if not (v.status & 0x80):
            self.icount = max(self.icount, self.next_frame)
        self.do_frame()

    def do_frame(self):
        self.frame += 1
        self.next_frame = self.icount + self.frame_len
        self.vdp.status |= 0x80
        # key events
        while self.key_events and self.key_events[0][0] <= self.frame:
            f, kind, chs = self.key_events.pop(0)
            for ch in chs:
                pos = self.key_pos(ch)
                if pos:
                    if kind == 'down':
                        self.keys.add(pos)
                    else:
                        self.keys.discard(pos)
        if self.on_frame:
            self.on_frame(self)

    def press(self, chars, at=None, hold=4):
        """chars: list/str of key names pressed together (e.g. ['FCTN','7'])"""
        if isinstance(chars, str):
            chars = [chars]
        at = self.frame + 2 if at is None else at
        self.key_events.append((at, 'down', chars))
        self.key_events.append((at + hold, 'up', chars))
        self.key_events.sort(key=lambda e: e[0])
        return at + hold

    def run(self, max_instr=50_000_000, until_frame=None):
        n = 0
        while n < max_instr:
            if until_frame is not None and self.frame >= until_frame:
                return True
            # emulate the VDP status flag: reading status warps (hook in rb)
            self.step()
            n += 1
        return False

    def screenshot(self, path, scale=3):
        img, over = self.vdp.render()
        if scale != 1:
            img = img.resize((256 * scale, 192 * scale), Image.NEAREST)
        img.save(path)
        return over


# hook the status read to warp time
_orig_rb = Machine.rb


def _rb(self, a):
    a &= 0xFFFF
    if 0x8800 <= a < 0x8C00 and (a & 2):
        if not (self.vdp.status & 0x80):
            self.icount = max(self.icount, self.next_frame)
            self.do_frame()
        return self.vdp.read_status()
    return _orig_rb(self, a)


Machine.rb = _rb
