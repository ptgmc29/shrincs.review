# Check emu2.lat() against the bit-exact Rocket MulDiv s_mul port (rocket_muldiv_model.py, from FND-195389/FND-196688 evidence).
import random, sys; sys.path.insert(0,'.')
from rocket_muldiv_model import rocket_mul
from emu2 import lat
random.seed(9); bad=0; M=(1<<64)-1
for k in range(100000):
    bl=random.randint(0,64); a=random.getrandbits(bl) if bl else 0; lo,cy=rocket_mul(a,random.getrandbits(64)); bad+= (cy!=lat(a))
print('emu2.lat vs bit-exact Multiplier.scala port, 100000 random rs1: mismatches', bad)
print('rs1 = 0 ->', rocket_mul(0,12345)[1], 'cycles; rs1 = 2^57-1 ->', rocket_mul((1<<57)-1,12345)[1], 'cycles')
