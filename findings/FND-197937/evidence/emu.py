#!/usr/bin/env python3
"""Run h.elf (pinned libsecp521r1 5576d1da, rv32imc clang -O2, 21x25 INT64) in Unicorn and charge every executed MUL
the lowRISC Ibex RV32MSlow latency (rtl/ibex_multdiv_slow.sv, data_ind_timing=0; doc instruction_decode_execute.rst:
'clog2(op_b) + 1 cycles (for MUL)'), modelled as max(bitlen(rs2),1)+1 (same model as FND-196267). MULH* fixed, not counted."""
import re, struct, os, bisect
from unicorn import *
from unicorn.riscv_const import *
from elftools.elf.elffile import ELFFile
ELF=os.environ.get('ELF','h.elf'); DIS=os.environ.get('DIS','h2.dis')
RN=['zero','ra','sp','gp','tp','t0','t1','t2','s0','s1','a0','a1','a2','a3','a4','a5','a6','a7','s2','s3','s4','s5','s6','s7','s8','s9','s10','s11','t3','t4','t5','t6']
REG={n:UC_RISCV_REG_X0+i for i,n in enumerate(RN)}; REG['fp']=REG['s0']
muls={}
for line in open(DIS):
    m=re.match(r'\s*([0-9a-f]+):\s+mul\s+(\w+),\s*(\w+),\s*(\w+)\s*$',line)
    if m: muls[int(m.group(1),16)]=(m.group(3),m.group(4))
f=ELFFile(open(ELF,'rb'))
syms=[(s['st_value'],s['st_size'],s.name) for s in f.get_section_by_name('.symtab').iter_symbols() if s['st_info']['type']=='STT_FUNC' and s['st_size']]
syms.sort(); starts=[s[0] for s in syms]
def fn(a):
    i=bisect.bisect_right(starts,a)-1
    return syms[i][2] if i>=0 and a<syms[i][0]+syms[i][1] else '?'
sym={s.name:s['st_value'] for s in f.get_section_by_name('.symtab').iter_symbols()}
def cost(b): return max(b.bit_length(),1)+1
class Run:
    def __init__(s):
        uc=Uc(UC_ARCH_RISCV,UC_MODE_RISCV32)
        s.img=[]
        for seg in f.iter_segments():
            if seg['p_type']!='PT_LOAD': continue
            lo=seg['p_vaddr']&~0xfff; hi=(seg['p_vaddr']+seg['p_memsz']+0xfff)&~0xfff
            uc.mem_map(lo,hi-lo); s.img.append((seg['p_vaddr'],seg.data()+b'\0'*(seg['p_memsz']-seg['p_filesz'])))
        uc.mem_map(0x80000000-0x200000,0x200000)
        s.uc=uc
        for a in muls: uc.hook_add(UC_HOOK_CODE,s.onmul,begin=a,end=a)
        uc.hook_add(UC_HOOK_INTR,lambda u,i,d:u.emu_stop())
    def onmul(s,uc,addr,size,d):
        b=uc.reg_read(REG[muls[addr][1]]); c=cost(b); s.cyc+=c; s.n+=1
        if s.per is not None:
            k=fn(addr); s.per[k]=s.per.get(k,0)+c
    def go(s,mode,x,y=b'\0'*66,per=False):
        uc=s.uc
        for va,data in s.img: uc.mem_write(va,data)
        uc.mem_write(sym['g_mode'],struct.pack('<I',mode)); uc.mem_write(sym['g_in'],x); uc.mem_write(sym['g_in2'],y)
        s.cyc=0; s.n=0; s.per={} if per else None
        uc.reg_write(UC_RISCV_REG_SP,0x7ffff000); uc.reg_write(UC_RISCV_REG_RA,0)
        if '__global_pointer$' in sym: uc.reg_write(UC_RISCV_REG_GP,sym['__global_pointer$'])
        uc.emu_start(sym['hstart'],0)
        return s.cyc,s.n,bytes(uc.mem_read(sym['g_out'],132)),s.per
