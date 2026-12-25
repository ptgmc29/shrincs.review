# Bit-level port of rocket-chip src/main/scala/rocket/Multiplier.scala (commit 052ab7b5) s_mul state,
# for MUL (low half, isHi=false), w=mulw=64, mulUnroll=8, mulEarlyOut=true (WithNBigCores / WithFastMulDiv on RV64).
# Returns (low 64-bit result, number of cycles spent in s_mul). Fixed overhead (req -> s_done_mul -> resp) not counted.
import random
W=64; U=8; M=(1<<W)-1
def bits(x,hi,lo): return (x>>lo)&((1<<(hi-lo+1))-1)
def sint(x,n): return x-(1<<n) if x>>(n-1)&1 else x
def rocket_mul(in1,in2):
    # io.req.fire: remainder := lhs_in ; divisor := Cat(rhs_sign, rhs_in); count := 0 (not halfWidth); isHi := false
    # MUL: lhsSigned/rhsSigned are don't-care (X); for MUL low half the result is sign-independent; take unsigned.
    remainder=in1 & M            # 2*mulw+2 bits register
    divisor=in2 & M              # rhs_sign=0
    neg_out=False
    count=0; cycles=0
    while True:
        cycles+=1
        mulReg=(bits(remainder,2*W+1,W+1)<<W)|bits(remainder,W-1,0)
        mplierSign=bits(remainder,W,W)
        mplier=bits(mulReg,W-1,0)
        accum=sint(bits(mulReg,2*W,W),W+1)
        mpcand=sint(divisor,W+1)
        prod=sint((mplierSign<<U)|bits(mplier,U-1,0),U+1)*mpcand+accum
        nextMulReg=((prod & ((1<<(W+U+1))-1))<<(W-U))|bits(mplier,W-1,U)
        nextMplierSign= (count==W//U-2) and neg_out
        eOutMask=bits(((-1<<W)>>((count*U)%(1<<6))) & ((1<<(2*W+2))-1),W-1,0)
        eOut = count!=W//U-1 and count!=0 and (mplier & ~eOutMask & M)==0
        eOutRes=(mulReg>>((W-count*U)%(1<<6)))
        nextMulReg1=(bits(nextMulReg,2*W,W)<<W)|bits(eOutRes if eOut else nextMulReg,W-1,0)
        remainder=((nextMulReg1>>W)<<(W+1))|(int(nextMplierSign)<<W)|bits(nextMulReg1,W-1,0)
        count+=1
        if eOut or count-1==W//U-1:
            return bits(remainder,W-1,0), cycles
def closed_form(x):
    for c in range(1,W//U-1):
        if x>>(U*c)==0: return c+1
    return W//U
if __name__=='__main__':
    random.seed(1)
    n=0
    for k in range(200000):
        bl=random.randint(0,64); a=random.getrandbits(bl) if bl else 0; b=random.getrandbits(64)
        lo,cy=rocket_mul(a,b)
        assert lo==(a*b)&M,(a,b)
        assert cy==closed_form(a),(a,cy)
        n+=1
    print("model checked:",n,"products correct (low 64 bits), cycles == closed form")
    for bl in (8,16,40,48,49,56,57,58,64):
        a=(1<<bl)-1; print("rs1 bitlen %2d -> s_mul cycles %d"%(bl,rocket_mul(a,12345)[1]))
    print("cycles independent of rs2:", {rocket_mul(0x3ffffffffff,b)[1] for b in (0,1,M,1<<57)})

# Added for this check: emu.py's lat() equals the bit-exact port for MUL rs1 values.
if __name__=='__main__':
    import sys; sys.path.insert(0,'.'); from emu import lat
    random.seed(9); bad=0
    for k in range(100000):
        bl=random.randint(0,64); a=random.getrandbits(bl) if bl else 0
        bad += lat(a)!=rocket_mul(a,random.getrandbits(64))[1]
    for s in (-1,-(1<<30),-(1<<61)): bad += lat(s & M)!=rocket_mul(s & M,7)[1]
    print("emu.py lat() vs bit-exact port, 100003 operands incl. negatives: mismatches", bad)
