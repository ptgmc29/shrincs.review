import sys,re,subprocess; sys.path.insert(0,'.')
from emu import Emu
from unicorn.riscv_const import *
elf=sys.argv[1]
e=Emu(elf)
dis=subprocess.run(['riscv64-unknown-elf-objdump','-d',elf],capture_output=True,text=True).stdout
csr=[int(m.group(1),16) for m in re.finditer(r'\n\s*([0-9a-f]+):\s+\S+\s+csrr\s+\w+,\s*mcycle',dis)]
snaps=[]
for a in csr: e.uc.hook_add(1<<2,lambda uc,addr,size,ud: snaps.append(e.cost),begin=a,end=a)  # UC_HOOK_CODE
# init .data: copy LMA->VMA like crt0
sy=e.sy; ds,de,er=sy['__data_start__'],sy['__data_end__'],sy['__erodata']
e.uc.mem_write(ds,bytes(e.uc.mem_read(er,de-ds)))
e.uc.reg_write(UC_RISCV_REG_SP,0x200bfff0); e.uc.reg_write(UC_RISCV_REG_RA,0x3fff0)
try:
    e.uc.emu_start(sy['main'],0x3fff0,count=200_000_000)
except Exception as ex: print('emu stop',ex)
d=[snaps[i+1]-snaps[i] for i in range(0,len(snaps)-1,2)]
print('model cost per timed call:',d)
