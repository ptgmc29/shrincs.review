import re,sys,statistics as S
rows=[(l.split()[1],int(re.search(r' sum=(\d+)',l).group(1)), int(re.search(r'modinv32_sum=(\d+)',l).group(1))) for l in open(sys.argv[1]) if l.startswith('x=')]
first=[r for r in rows]; rand=rows[9:]  # rows 0-8: 1,1,2,2,3,3,n-1,n-2,2^520 (reps included)
for i,n in ((1,'sum'),(2,'fn_sum')):
    v=[r[i] for r in rand]; print(f'# random inputs only ({len(v)}): {n} distinct {len(set(v))} min {min(v)} max {max(v)} spread {max(v)-min(v)} sd {S.pstdev(v):.1f}')
