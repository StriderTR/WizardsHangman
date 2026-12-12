#!/usr/bin/env python3
"""
tmsasm.py - small two-pass TMS9900 assembler (xas99-style syntax subset).

Supported: all TMS9900 instructions, labels, EQU, AORG, EVEN, DATA, BYTE, TEXT,
BSS, COPY "file", DEF/REF/IDT/TITL/LIST/UNL/PAGE/END (ignored), expressions
(+ - * / & | ^ ~ parentheses, >HEX, :BINARY, 'c', $, symbols).

usage:  tmsasm.py src.a99 -o out.bin [-b BASEADDR] [-s symbols.json] [-l listing.txt]
The output is the raw image of the first AORG region (or contiguous regions).
"""
import re, sys, os, json

class AsmError(Exception):
    pass

FMT1 = {'SZC':0x4000,'SZCB':0x5000,'S':0x6000,'SB':0x7000,'C':0x8000,'CB':0x9000,
        'A':0xA000,'AB':0xB000,'MOV':0xC000,'MOVB':0xD000,'SOC':0xE000,'SOCB':0xF000}
FMT3 = {'COC':0x2000,'CZC':0x2400,'XOR':0x2800,'XOP':0x2C00,'MPY':0x3800,'DIV':0x3C00}
CRU  = {'LDCR':0x3000,'STCR':0x3400}
SHIFT= {'SRA':0x0800,'SRL':0x0900,'SLA':0x0A00,'SRC':0x0B00}
FMT6 = {'BLWP':0x0400,'B':0x0440,'X':0x0480,'CLR':0x04C0,'NEG':0x0500,'INV':0x0540,
        'INC':0x0580,'INCT':0x05C0,'DEC':0x0600,'DECT':0x0640,'BL':0x0680,'SWPB':0x06C0,
        'SETO':0x0700,'ABS':0x0740}
FMT7 = {'IDLE':0x0340,'RSET':0x0360,'RTWP':0x0380,'CKON':0x03A0,'CKOF':0x03C0,'LREX':0x03E0}
IMMR = {'LI':0x0200,'AI':0x0220,'ANDI':0x0240,'ORI':0x0260,'CI':0x0280}
REGONLY = {'STWP':0x02A0,'STST':0x02C0}
IMMONLY = {'LWPI':0x02E0,'LIMI':0x0300}
JUMPS = {'JMP':0x1000,'JLT':0x1100,'JLE':0x1200,'JEQ':0x1300,'JHE':0x1400,'JGT':0x1500,
         'JNE':0x1600,'JNC':0x1700,'JOC':0x1800,'JNO':0x1900,'JL':0x1A00,'JH':0x1B00,'JOP':0x1C00}
CRUBIT = {'SBO':0x1D00,'SBZ':0x1E00,'TB':0x1F00}
IGNORED = {'DEF','REF','IDT','TITL','LIST','UNL','PAGE','END','SREF','RORG'}

TOKEN = re.compile(r"""\s*(
    >[0-9A-Fa-f]+ | 0[xX][0-9A-Fa-f]+ | :[01]+ | \d+ |
    '(?:[^']|'')' | [A-Za-z_.][A-Za-z0-9_$.]* | \$ | <<|>> | [-+*/&|^~()%]
)""", re.X)


class Assembler:
    def __init__(self, include_dirs=None):
        self.sym = {}
        for i in range(16):
            self.sym['R%d' % i] = i
        self.inc = include_dirs or ['.']
        self.listing = []

    # ---------- source reading ----------
    def read(self, path, depth=0):
        if depth > 8:
            raise AsmError('COPY nesting too deep')
        out = []
        with open(path, encoding='utf-8') as f:
            for n, line in enumerate(f, 1):
                line = line.rstrip('\r\n')
                m = re.match(r'^\s+COPY\s+"([^"]+)"', line, re.I)
                if m:
                    p = None
                    for d in [os.path.dirname(path)] + self.inc:
                        c = os.path.join(d, m.group(1))
                        if os.path.exists(c):
                            p = c
                            break
                    if not p:
                        raise AsmError('%s:%d: cannot COPY %s' % (path, n, m.group(1)))
                    out += self.read(p, depth + 1)
                else:
                    out.append((os.path.basename(path), n, line))
        return out

    # ---------- expression ----------
    def ev(self, expr, pc, final=True):
        expr = expr.strip()
        if not expr:
            raise AsmError('empty expression')
        pos = 0
        out = []
        while pos < len(expr):
            m = TOKEN.match(expr, pos)
            if not m:
                raise AsmError('bad expression: ' + expr)
            t = m.group(1)
            pos = m.end()
            if t[0] == '>' and len(t) > 1 and t != '>>':
                out.append(str(int(t[1:], 16)))
            elif t[:2].lower() == '0x':
                out.append(str(int(t, 16)))
            elif t[0] == ':' and len(t) > 1:
                out.append(str(int(t[1:], 2)))
            elif t[0].isdigit():
                out.append(str(int(t)))
            elif t[0] == "'":
                body = t[1:-1].replace("''", "'")
                out.append(str(ord(body)))
            elif t == '$':
                out.append(str(pc))
            elif t[0].isalpha() or t[0] in '_.':
                key = t.upper() if t.upper() in self.sym and t not in self.sym else t
                if key in self.sym:
                    out.append(str(self.sym[key]))
                elif final:
                    raise AsmError('undefined symbol ' + t)
                else:
                    out.append('0')
            elif t == '/':
                out.append('//')
            else:
                out.append(t)
        try:
            return int(eval(''.join(out), {'__builtins__': {}}, {}))
        except Exception as e:
            raise AsmError('cannot evaluate %r: %s' % (expr, e))

    # ---------- operand helpers ----------
    @staticmethod
    def split_ops(s):
        ops, cur, depth, inq = [], '', 0, False
        for ch in s:
            if ch == "'":
                inq = not inq
            if not inq:
                if ch == '(':
                    depth += 1
                elif ch == ')':
                    depth -= 1
                elif ch == ',' and depth == 0:
                    ops.append(cur)
                    cur = ''
                    continue
            cur += ch
        if cur != '':
            ops.append(cur)
        return ops

    def reg(self, s, pc, final):
        v = self.ev(s, pc, final)
        if not 0 <= v <= 15:
            raise AsmError('bad register ' + s)
        return v

    def gen(self, s, pc, final):
        """returns (T, reg, extra or None)"""
        s = s.strip()
        if s.startswith('*'):
            if s.endswith('+'):
                return 3, self.reg(s[1:-1], pc, final), None
            return 1, self.reg(s[1:], pc, final), None
        if s.startswith('@'):
            body = s[1:]
            if body.endswith(')'):
                depth = 0
                for i in range(len(body) - 1, -1, -1):
                    if body[i] == ')':
                        depth += 1
                    elif body[i] == '(':
                        depth -= 1
                        if depth == 0:
                            break
                inner = body[i + 1:-1]
                head = body[:i]
                if head.strip():
                    try:
                        r = self.reg(inner, pc, final)
                        return 2, r, self.ev(head, pc, final) & 0xFFFF
                    except AsmError:
                        pass
            return 2, 0, self.ev(body, pc, final) & 0xFFFF
        return 0, self.reg(s, pc, final), None

    # ---------- line parsing ----------
    @staticmethod
    def parse_line(line):
        if not line.strip() or line[0] in '*;':
            return None, None, ''
        label = None
        rest = line
        if line[0] not in ' \t':
            m = re.match(r'(\S+)', line)
            label = m.group(1).rstrip(':')
            rest = line[m.end():]
        rest = rest.strip()
        if not rest:
            return label, None, ''
        parts = rest.split(None, 1)
        op = parts[0].upper()
        operand = ''
        if len(parts) > 1:
            s = parts[1].lstrip()
            inq = False
            end = len(s)
            i = 0
            while i < len(s):
                ch = s[i]
                if ch == "'":
                    inq = not inq
                elif ch in ' \t' and not inq:
                    end = i
                    break
                i += 1
            operand = s[:end]
        return label, op, operand

    # ---------- main ----------
    def assemble(self, path):
        lines = self.read(path)
        for final in (False, True):
            self.regions = []
            self.cur = None
            pc = 0
            self.listing = []
            for fname, n, line in lines:
                try:
                    label, op, operand = self.parse_line(line)
                    if label and op != 'EQU':
                        if not final and label in self.sym and self.sym[label] != pc and label not in self._eqs():
                            pass
                        self.sym[label] = pc
                    if op is None:
                        continue
                    pc = self.do_op(label, op, operand, pc, final)
                except AsmError as e:
                    raise AsmError('%s:%d: %s\n    %s' % (fname, n, e, line.strip()))
        return self.regions

    def _eqs(self):
        return ()

    def emit(self, words_or_bytes, pc, as_bytes=False, final=True):
        if self.cur is None:
            self.cur = [pc, bytearray()]
            self.regions.append(self.cur)
        data = bytearray()
        if as_bytes:
            data += bytes(b & 0xFF for b in words_or_bytes)
        else:
            for w in words_or_bytes:
                data += bytes([(w >> 8) & 0xFF, w & 0xFF])
        if self.cur[0] + len(self.cur[1]) != pc:
            self.cur = [pc, bytearray()]
            self.regions.append(self.cur)
        self.cur[1] += data
        return pc + len(data)

    def do_op(self, label, op, operand, pc, final):
        ops = self.split_ops(operand) if operand else []
        if op == 'EQU':
            if not label:
                raise AsmError('EQU needs a label')
            self.sym[label] = self.ev(ops[0], pc, final) & 0xFFFFFFFF
            return pc
        if op == 'AORG':
            self.cur = None
            return self.ev(ops[0], pc, True) & 0xFFFF
        if op == 'EVEN':
            if pc & 1:
                pc = self.emit([0], pc, True, final)
            return pc
        if op in IGNORED:
            return pc
        if op == 'DATA':
            return self.emit([self.ev(o, pc, final) & 0xFFFF for o in ops], pc, False, final)
        if op in ('BYTE', 'TEXT'):
            vals = []
            for o in ops:
                o = o.strip()
                neg = False
                if op == 'TEXT' and o.startswith('-'):
                    neg = True
                    o = o[1:]
                if o.startswith("'") and len(o) >= 2 and o.endswith("'") and (len(o.replace("''", "'")) != 3 or op == 'TEXT'):
                    vals += [ord(c) for c in o[1:-1].replace("''", "'")]
                    if neg:
                        vals[-1] = (-vals[-1]) & 0xFF
                else:
                    vals.append(self.ev(o, pc, final) & 0xFF)
            return self.emit(vals, pc, True, final)
        if op == 'BSS':
            n = self.ev(ops[0], pc, True)
            return self.emit([0] * n, pc, True, final)
        return self.do_instr(op, ops, pc, final)

    def do_instr(self, op, ops, pc, final):
        W = []
        if op == 'NOP':
            return self.emit([0x1000], pc, False, final)
        if op == 'RT':
            return self.emit([0x045B], pc, False, final)
        if op in FMT1:
            t1, r1, e1 = self.gen(ops[0], pc, final)
            t2, r2, e2 = self.gen(ops[1], pc, final)
            W = [FMT1[op] | (t2 << 10) | (r2 << 6) | (t1 << 4) | r1]
            if e1 is not None:
                W.append(e1)
            if e2 is not None:
                W.append(e2)
        elif op in FMT3:
            t1, r1, e1 = self.gen(ops[0], pc, final)
            r2 = self.ev(ops[1], pc, final) & 15
            W = [FMT3[op] | (r2 << 6) | (t1 << 4) | r1]
            if e1 is not None:
                W.append(e1)
        elif op in CRU:
            t1, r1, e1 = self.gen(ops[0], pc, final)
            c = self.ev(ops[1], pc, final)
            if not 1 <= c <= 16:
                raise AsmError('bad CRU count')
            W = [CRU[op] | ((c & 15) << 6) | (t1 << 4) | r1]
            if e1 is not None:
                W.append(e1)
        elif op in SHIFT:
            r = self.reg(ops[0], pc, final)
            c = self.ev(ops[1], pc, final)
            if not 0 <= c <= 15:
                raise AsmError('bad shift count')
            W = [SHIFT[op] | (c << 4) | r]
        elif op in FMT6:
            t1, r1, e1 = self.gen(ops[0], pc, final)
            W = [FMT6[op] | (t1 << 4) | r1]
            if e1 is not None:
                W.append(e1)
        elif op in FMT7:
            W = [FMT7[op]]
        elif op in IMMR:
            r = self.reg(ops[0], pc, final)
            W = [IMMR[op] | r, self.ev(ops[1], pc, final) & 0xFFFF]
        elif op in REGONLY:
            W = [REGONLY[op] | self.reg(ops[0], pc, final)]
        elif op in IMMONLY:
            W = [IMMONLY[op], self.ev(ops[0], pc, final) & 0xFFFF]
        elif op in JUMPS:
            tgt = self.ev(ops[0], pc, final)
            d = (tgt - (pc + 2)) // 2
            if final and (not -128 <= d <= 127 or (tgt - (pc + 2)) & 1):
                raise AsmError('jump out of range (%d words) to %04X' % (d, tgt))
            W = [JUMPS[op] | (d & 0xFF)]
        elif op in CRUBIT:
            d = self.ev(ops[0], pc, final)
            W = [CRUBIT[op] | (d & 0xFF)]
        else:
            raise AsmError('unknown opcode ' + op)
        return self.emit(W, pc, False, final)


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('src')
    ap.add_argument('-o', required=True)
    ap.add_argument('-s', help='symbol json')
    ap.add_argument('-I', action='append', default=[])
    a = ap.parse_args()
    asm = Assembler(a.I + ['.'])
    regs = asm.assemble(a.src)
    if len(regs) != 1:
        # merge regions into a flat image from lowest address
        lo = min(r[0] for r in regs)
        hi = max(r[0] + len(r[1]) for r in regs)
        img = bytearray(hi - lo)
        for s, d in regs:
            img[s - lo:s - lo + len(d)] = d
    else:
        lo, img = regs[0][0], regs[0][1]
    open(a.o, 'wb').write(img)
    if a.s:
        json.dump({k: v for k, v in asm.sym.items() if not re.match(r'^R\d+$', k)}, open(a.s, 'w'), indent=0)
    print('assembled %s: %d bytes at >%04X' % (a.src, len(img), lo))


if __name__ == '__main__':
    try:
        main()
    except AsmError as e:
        print('ASM ERROR:', e)
        sys.exit(1)
