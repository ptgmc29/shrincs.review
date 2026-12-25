import sys
b=open(sys.argv[1],'rb').read(); b+=b'\0'*((-len(b))%4)
with open(sys.argv[2],'w') as f:
    for i in range(0,len(b),4): f.write('%02x%02x%02x%02x\n'%(b[i],b[i+1],b[i+2],b[i+3]))
