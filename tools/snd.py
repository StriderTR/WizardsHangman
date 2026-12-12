"""Music / sound data for Texas Hangman 99 (original tunes). TMS9919: divisor = 111860.8 / f (10 bit, 1..1023)."""
NAMES = {'C':0,'C#':1,'Db':1,'D':2,'D#':3,'Eb':3,'E':4,'F':5,'F#':6,'Gb':6,'G':7,'G#':8,'Ab':8,'A':9,'A#':10,'Bb':10,'B':11}
LOW_MIDI = 45            # A2 = index 1
MAX_IDX = 52             # C7

def midi(name):
    import re
    m = re.match(r'^([A-G][#b]?)(\d)$', name)
    return NAMES[m.group(1)] + 12 * (int(m.group(2)) + 1)

def idx(name):
    if name in ('-', '='):
        return 0
    i = midi(name) - LOW_MIDI + 1
    assert 1 <= i <= MAX_IDX, name
    return i

def notetab():
    out = [0]
    for i in range(1, MAX_IDX + 1):
        f = 440.0 * 2 ** ((i + LOW_MIDI - 1 - 69) / 12)
        d = round(111860.8 / f)
        assert 1 <= d <= 1023
        out.append(d)
    return out

def steps_to_events(mel, bas, frames):
    """mel/bas: lists of note names ('-' rest, '=' hold). returns bytes of (dur, n0, n1) events."""
    assert len(mel) == len(bas)
    cur = []
    last0 = last1 = 0
    for m, b in zip(mel, bas):
        n0 = last0 if m == '=' else idx(m)
        n1 = last1 if b == '=' else idx(b)
        if m == '=' or b == '=' or not cur or (n0, n1) != (cur[-1][1], cur[-1][2]) or False:
            pass
        # merge when both voices continue
        if cur and m == '=' and b == '=':
            cur[-1][0] += frames
        else:
            cur.append([frames, n0, n1])
        last0, last1 = n0, n1
    return cur

def bars(text):
    return text.split()

def build_tune(mel_text, bas_text, frames, loop=False):
    mel = mel_text.split()
    bas = bas_text.split()
    ev = steps_to_events(mel, bas, frames)
    out = bytearray()
    for d, a, b in ev:
        while d > 254:
            out += bytes([254, a, b]); d -= 254
        out += bytes([d, a, b])
    out += bytes([0xFF if loop else 0])
    return bytes(out)

# ---- title: spooky minor loop (A minor, eighth = 12 frames)
T_MEL = """
A4 C5 E5 C5 A4 C5 E5 C5   G#4 B4 E5 B4 G#4 B4 E5 B4   A4 C5 E5 C5 A4 C5 F5 E5   D5 = C5 = B4 = A4 -
F5 A5 F5 D5 F5 D5 B4 D5   E5 G#5 E5 B4 E5 B4 G#4 B4   A4 C5 E5 A5 E5 C5 A4 C5   B4 = G#4 = A4 = = -
"""
T_BAS = """
A2 - E3 - A2 - E3 -   E3 - B3 - E3 - B3 -   A2 - E3 - A2 - E3 -   D3 - A3 - E3 - G#3 -
D3 - A3 - D3 - A3 -   E3 - B3 - E3 - B3 -   A2 - E3 - A2 - E3 -   E3 - E3 - A2 = = -
"""
TITLE = build_tune(T_MEL, T_BAS, 12, loop=True)
# ---- in-game: slow eerie D-minor loop (eighth = 16 frames), played quietly
G_MEL = """
A4 = = = F4 = E4 =   D4 = = = = = = =   A4 = = = Bb4 = A4 =   G4 = F4 = E4 = = =
D5 = = = C5 = A4 =   F4 = = = E4 = = =   Bb4 = A4 = G4 = F4 =   E4 = = = = = - -
"""
G_BAS = """
D3 = = = A2 = = =   D3 = = = A2 = = =   Bb2 = = = F3 = = =   G3 = = = D3 = = =
D3 = = = A2 = = =   A2 = = = E3 = = =   Bb2 = = = G3 = = =   A2 = = = = = = =
"""
GAME = build_tune(G_MEL, G_BAS, 16, loop=True)
WIN = build_tune("C5 E5 G5 C6 = G5 C6 = = =", "C3 - G3 - C3 - E3 = = =", 9)
LOSE = build_tune("D5 = = C#5 = = C5 = = B4 = = = = = = = - -", "A2 = = A2 = = A2 = = A2 = = = = = = = - -", 12)
def sfx(*pairs):
    out = bytearray()
    for f, n in pairs:
        out += bytes([f, idx(n)])
    out += b'\x00\x00'
    return bytes(out)
SFX_GOOD = sfx((4, 'C6'), (7, 'E6'))
SFX_ZAP = sfx((2,'E6'),(2,'C6'),(2,'A5'),(2,'E5'),(3,'A4'),(8,'A2'))
SFX_DUP = sfx((4, 'A3'),)
SFX_DOOR = sfx((3,'C3'),(3,'D3'),(3,'C3'),(3,'D#3'),(3,'C3'),(3,'D3'),(3,'C3'))
SFX_DROP = sfx((2,'A4'),(2,'F4'),(2,'D4'),(2,'B3'),(2,'G3'),(2,'E3'),(2,'C3'),(10,'A2'))
SFX_HOP = sfx((2,'A3'),(3,'E3'))
