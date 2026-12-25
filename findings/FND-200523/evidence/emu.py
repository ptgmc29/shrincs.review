"""Emulate an rv32emc ELF of the pinned library with Unicorn; cost model from the openE902 RTL:
each executed mul/mulh/mulhu/mulhsu adds ff1(|rs2|) cycles (signed magnitude for mul/mulh, unsigned for mulhu/mulhsu), 0 for rs2 in {0,1}."""
import sys, struct, subprocess, re
from unicorn import *
from unicorn.riscv_const import *
def syms(elf):
    out=subprocess.run(['riscv64-unknown-elf-nm',elf],capture_output=True,text=True).stdout
    return {l.split()[2]:int(l.split()[0],16) for l in out.splitlines() if len(l.split())==3}
def mulsites(elf):
    out=subprocess.run(['riscv64-unknown-elf-objdump','-d',elf],capture_output=True,text=True).stdout
    s={}
    for l in out.splitlines():
        m=re.match(r'\s*([0-9a-f]+):\s+([0-9a-f]{8})\s+(mul|mulh|mulhu|mulhsu)\s',l)
        if m: s[int(m.group(1),16)]=(m.group(3),(int(m.group(2),16)>>20)&31)
    return s
REG={i:getattr(sys.modules['unicorn.riscv_const'],'UC_RISCV_REG_X%d'%i) for i in range(32)}
def ff1(v): return max(v.bit_length()-1,0)
class Emu:
    def __init__(s,elf):
        s.elf=elf; s.sy=syms(elf); s.sites=mulsites(elf)
        subprocess.run(['riscv64-unknown-elf-objcopy','-O','binary',elf,elf+'.bin'],check=True)
        s.img=open(elf+'.bin','rb').read()
        s.uc=Uc(UC_ARCH_RISCV,UC_MODE_RISCV32)
        s.uc.mem_map(0,0x40000); s.uc.mem_map(0x20000000,0x100000); s.uc.mem_map(0x6000f000,0x1000)
        s.uc.mem_write(0,s.img)
        s.cost=0; s.out=[]; s.nmul=0
        for a in s.sites: s.uc.hook_add(UC_HOOK_CODE,s.onmul,begin=a,end=a)
    def onmul(s,uc,addr,size,ud):
        op,rs2=s.sites[addr]; v=uc.reg_read(REG[rs2])&0xffffffff
        if op in ('mul','mulh') and v>>31: v=(-v)&0xffffffff
        s.cost+=ff1(v); s.nmul+=1
    def call(s,fn,inp=b'',maxi=50_000_000):
        if inp: s.uc.mem_write(0x20080000,inp)
        s.uc.reg_write(UC_RISCV_REG_SP,0x200bfff0); s.uc.reg_write(UC_RISCV_REG_RA,0x3fff0)
        s.cost=0; s.nmul=0
        s.uc.emu_start(s.sy[fn],0x3fff0,count=maxi)
        return s.cost, s.nmul, bytes(s.uc.mem_read(0x20081000,66))
if __name__=='__main__':
    e=Emu(sys.argv[1]); print(len(e.sites),'mul sites')
