import subprocess,sys,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC=R+'/src';OUT=R+'/build';T=R+'/tools'
def asm(src,out):
    r=subprocess.run([sys.executable,T+'/tmsasm.py',src,'-o',out,'-I',SRC],capture_output=True,text=True)
    print(r.stdout.strip(),r.stderr.strip())
    if r.returncode: sys.exit(1)

# word table: one master list sorted by length; each level is a contiguous range (8-byte entries)
sys.path.insert(0,T)
import wizwords
_W=sorted(set(wizwords.words()),key=lambda w:(len(w),w))
_lv=[(4,5),(5,6),(6,7),(7,8)]
_rng=[]
for lo,hi in _lv:
    ix=[i for i,w in enumerate(_W) if lo<=len(w)<=hi]
    _rng.append((ix[0],len(ix)))
_lines=['LVT    DATA '+','.join('WLST+%d,%d'%(a*8,c) for a,c in _rng),'WLST']
for w in _W:
    _lines.append('       BYTE '+','.join(str(ord(c)) for c in w.ljust(8,'\0')) if False else '       BYTE '+','.join(str(ord(c)) if c!='\0' else '0' for c in w.ljust(8,'\0')))
open(SRC+'/words.inc','w').write('\n'.join(_lines)+'\n')
print('words',len(_W),_rng)

import snd
def _wl(name,arr):
    return name+'\n'+'\n'.join('       DATA '+','.join(str(x) for x in arr[i:i+8]) for i in range(0,len(arr),8))+'\n'
def _bl(name,bs):
    return name+'\n'+'\n'.join('       BYTE '+','.join(str(x) for x in bs[i:i+16]) for i in range(0,len(bs),16))+'\n'
_s='       EVEN\n'+_wl('D_NOTES',snd.notetab())
for _n in ('TITLE','GAME','WIN','LOSE','SFX_GOOD','SFX_ZAP','SFX_DUP','SFX_DOOR','SFX_DROP','SFX_HOP'):
    _s+=_bl('D_'+_n,getattr(snd,_n))
_s+='       EVEN\n'
open(SRC+'/snd.inc','w').write(_s)
import json,re,math
# ---- data bank
r=subprocess.run([sys.executable,T+'/tmsasm.py',SRC+'/dbank.a99','-o',OUT+'/dbank.bin','-I',SRC,'-s',OUT+'/dbank_sym.json'],capture_output=True,text=True)
print(r.stdout.strip(),r.stderr.strip())
if r.returncode: sys.exit(1)
dbk=open(OUT+'/dbank.bin','rb').read()
CHD=0x1F80-0x40
assert len(dbk)<=CHD,len(dbk)
syms=json.load(open(OUT+'/dbank_sym.json'))
r=subprocess.run([sys.executable,T+'/tmsasm.py',SRC+'/wbank.a99','-o',OUT+'/wbank.bin','-I',SRC,'-s',OUT+'/wbank_sym.json'],capture_output=True,text=True)
print(r.stdout.strip(),r.stderr.strip())
if r.returncode: sys.exit(1)
wbk=open(OUT+'/wbank.bin','rb').read();assert len(wbk)<=CHD,len(wbk)
wsyms=json.load(open(OUT+'/wbank_sym.json'))
names=set()
for f in ('artdb.inc','dbgame.inc','snd.inc'):
    for l in open(SRC+'/'+f):
        m=re.match(r'^([A-Za-z_][A-Za-z_0-9]*)',l)
        if m and m.group(1) not in ('BYTE','DATA','TEXT','EVEN'): names.add(m.group(1))
def write_dsym(nb):
    s=''.join('%-8s EQU  %d\n'%(n,syms[n]) for n in sorted(names))
    s+=''.join('%-8s EQU  %d\n'%(n,wsyms[n]) for n in ('LVT','WLST'))
    s+='DBSEL  EQU  >%04X\nWBSEL  EQU  >%04X\n'%(0x6000+2*(nb+1),0x6000+2*(nb+2))
    open(SRC+'/dsym.inc','w').write(s)
write_dsym(3)
asm(SRC+'/main.a99',OUT+'/payload.bin')
pay=open(OUT+'/payload.bin','rb').read()
CH=0x1F80-0x40
nb=math.ceil(len(pay)/CH)
if nb!=3:
    write_dsym(nb);asm(SRC+'/main.a99',OUT+'/payload.bin');pay=open(OUT+'/payload.bin','rb').read();nb=math.ceil(len(pay)/CH)
if len(pay)&1: pay+=b'\0'
open(SRC+'/bootvars.inc','w').write('PAYW   EQU %d\nBANKW  EQU %d\n'%(len(pay)//2,CH//2))
asm(SRC+'/boot.a99',OUT+'/boot.bin')
boot=open(OUT+'/boot.bin','rb').read()
stub=bytes.fromhex('04e0600004606040')
banks=[]
b0=bytearray(b'\xff'*0x2000);b0[:len(boot)]=boot;banks.append(b0)
for i in range(nb):
    b=bytearray(b'\xff'*0x2000);c=pay[i*CH:(i+1)*CH];b[0x40:0x40+len(c)]=c;banks.append(b)
b=bytearray(b'\xff'*0x2000);b[0x40:0x40+len(dbk)]=dbk;banks.append(b)
b=bytearray(b'\xff'*0x2000);b[0x40:0x40+len(wbk)]=wbk;banks.append(b)
while len(banks)<8: banks.append(bytearray(b'\xff'*0x2000))
for b in banks:b[0x1F80:0x1F88]=stub
open(OUT+'/WizardsHangman8.bin','wb').write(b''.join(bytes(b) for b in banks))
print('payload',len(pay),'banks',nb,'data',len(dbk),'words',len(wbk))
