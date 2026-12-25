#!/usr/bin/env python3
"""Evidence for FND-099629: exact POSIX calendar dates of the 14 alternate
32-bit srand48 predecessor timestamps within 10^6 steps of S_1135 (from
FND-079949), and assertion that precisely one falls inside the 1990-2000 era.
Input list is from FND-079949 (accepted). No libraries beyond the stdlib.
Python 3.8+; finishes in milliseconds.
"""
import datetime

# From FND-079949 (predecessors of X_22701(871002724) = 0xd07002faa11d with
# low 16 bits 0x330E, at k <= 10^6).
ALTS = [
    (88237, 165489331),
    (153773, 1949557506),
    (219309, 1928239953),
    (284845, 101536672),
    (350381, 764414959),
    (415917, 3916874814),
    (481453, 968981645),
    (546989, 510670044),
    (612525, 2541940011),
    (678061, 2767824250),
    (743597, 1188322761),
    (809133, 2098402840),
    (874669, 1203097191),
    (940205, 2797373110),
]

ERA_LO = 631152000  # 1990-01-01T00:00:00Z
ERA_HI = 946684799  # 1999-12-31T23:59:59Z


def main() -> None:
    collisions = []
    for k, t in ALTS:
        dt = datetime.datetime.fromtimestamp(t, tz=datetime.timezone.utc)
        inside = ERA_LO <= t <= ERA_HI
        print(f"k={k:>7}  t={t:<10}  {dt.strftime('%Y-%m-%d %H:%M:%SZ')}  "
              f"year={dt.year}  in-1990-2000={'YES' if inside else 'no'}")
        if inside:
            collisions.append((k, t, dt))
    print(f"\ncollisions in 1990-2000: {len(collisions)} of {len(ALTS)}")
    assert len(collisions) == 1
    assert collisions[0][1] == 764414959 and collisions[0][2].year == 1994


if __name__ == "__main__":
    main()
